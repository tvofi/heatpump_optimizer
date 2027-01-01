#!/usr/bin/env python3
"""prune_refs.py — reconcile the remote branch refs down to main plus a few
development branches, archive-as-tags first, and never touch one a rule keeps.

    python3 tools/audit/seat/prune_refs.py [--repo OWNER/REPO] [--main main]
        [--refs-file FILE] [--prs-file FILE]
        [--archive-scope {all,orphans,none}] [--keep-residue]
        [--remote NAME] [--prs-limit N] [--prepr-receipts] [--json]
        [--verdicts-drained] [--roster-file FILE] [--via {push,api}]
        [--topic T] [--lossless] [--apply | --dry-run]
    python3 tools/audit/seat/prune_refs.py --self-test

WHY THIS EXISTS. The round-9 closure (#2086) leaves main plus at most three
development branches and archives every other ref as a tag. Doing that with a
session-local loop is decision 0013's defect shape -- the loop runs once, in a
scratch directory, and no later session can test it. This is the loop, once,
with the group brief's four rules and its four hazards written down as code.

THE RULES (from the R9-CLOSURE-BRANCHES brief):

  keep   `main`, and a ref whose pull request is OPEN -- deleting that head
         closes the pull request.
  delete   a ref already merged into main (decision 0010 keeps its commits as
         the merge's second parent, so nothing is lost).
  delete   an unmerged `handoff/*` ref whose pull request MERGED -- the head that
         merged superseded it (its commits are the pull request's, not this
         ref's).
  residue   a ref with no pull request, or only a CLOSED-unmerged one, has no
         rule that settles it: it is ENUMERATED and dispositioned individually.
         An audit-round evidence ref is the bulk of this; per the owner's
         2026-10-14 ruling it is archived as a tag first, so its citations
         survive, then its branch is deleted.

THE ARCHIVE ARM, and why it precedes every deletion. A deletion is
irreversible for a tip that is not yet reachable from anything else, and the
repository's ruleset protects `main` alone -- nothing stops a wrong deletion
of a branch. So each ref this plan deletes is FIRST retagged at its own commit
under `refs/tags/archive/<family>/<name>` (the branch's own name under
`archive/`; `v*` is the release namespace and stays clear). Tags are not
branches, so the end state -- main plus a few branches -- holds while the
evidence stays citable by tag. The plan is ORDERED: every `tag:` line precedes
every `delete:` line, and with `--archive-scope none` nothing is deleted
either, because an unarchived tip is the one deletion that cannot be undone.
`--archive-scope orphans` (tag only tips not reachable from main) is the
narrower arm the brief's step 3 describes; the default `all` is the owner's
2026-10-14 ruling ("the ~505 non-keep refs go to refs/tags/archive/... ").

THE HAZARDS, each a guard rather than a comment:

  main        `main` is never scheduled for any action; a plan that would act
              on it raises. The ruleset's deletion rule covers `main` and
              nothing else, so this is the one ref that must be reflexive.
  open PR     an open-pull-request ref is never scheduled for deletion, even
              if it also satisfies an earlier rule (the open-PR keep dominates
              -- asserted by a null control in --self-test).
  verdicts    `verdict/*` is the bus watcher's live channel (bus.sh reads the
              proposed and signed verdict refs); the plan REFUSES to schedule
              them for deletion unless `--verdicts-drained`, so pruning cannot
              race the last verdict post.
  citations   a ref cited by a brief that is deleted breaks the linter, not
              the build -- so the citation sweep is a PREREQUISITE of the
              deletion, never something this instrument can enforce. It prints
              the reminder rather than pretending to check it.

THE KEEP GUARDS (R10-CLOSEOUT-CLEANUP, carry 2). A live `claude/*` session
branch is kept whatever its tip (an orchestrator's own branch has a tip in
main and would otherwise read as merged). A `design/<group>` or
`design-verdict/<group>` ref is kept while `--roster-file` records the group
not done; the same ref of a done group is still deleted. With the tip ages
read (the live path), a young tip is kept. That is a tip younger than 6 h, or a
`dispatch/*` tip younger than 24 h. A tip whose age cannot be read is kept too: an age is
unknowable, never 0.

THE APPLY ARMS. `--via push` (the default) writes by `git push`. It pushes every tag as
a `<sha>:refs/tags/archive/<name>` refspec in chunks of 100, then a read-back
of the remote's tags. Then it runs `git push --delete` in the same chunks, aborting on the
first refusal. It makes no GitHub API write at all, where `--via api` makes one
REST write per tag and per delete (2N for N refs) against the shared token
budget. The push arm refuses before the first delete when a ref it would
delete has no tag at its own sha, apart from the names the plan itself lists
as deleted untagged. Those are a `ci-probe/*` ref, or a tip already in main under
`--archive-scope orphans`. Every delete is leased at the sha the plan read
and each delete chunk is atomic. So a ref that moved after the plan read it
(a seat still pushing mid-round) refuses its chunk and aborts the rest, and
survives at its new tip. `--via api` re-reads each ref before its DELETE and
stops on a moved one, and stops on its first refused write.

`--topic T` restricts the same classifier and the archive-first step to the
refs of one topic (`handoff/T`, `handoff-body/T`, their `-rN` variants and
`dispatch/*T*`). It refuses the whole topic, touching nothing, when any of
its tips has a `+` line in `git cherry <main> <tip>` (content not on main). It also refuses
when any ref of it has an open pull request.

THE LOSSLESS ARM (R11-CLOSEOUT-BRANCH-CLEANUP). `--lossless` deletes a ref
only on proof that nothing unmerged is lost: its tip is reachable from main, or
a pull request from it merged or closed and merging its tip into main yields
main's own tree (`merge_adds_nothing`). Every other ref is kept as
`keep-unproven-unmerged`, so the residue, an unmerged `handoff/*` ref and a
`ci-probe/*` ref are kept unless proved. It requires `--roster-file`.

THE NAMED KEEP. A ref an OPEN pull request names (its head, its base, or a
token of its body) or a live roster group names (`branch_of`, or a token of
its record) is kept in every mode. Deleting it cuts a citation still followed.

`--apply` is required to act; `--dry-run` states the default; without it (the default) the run is a dry plan:
nothing remote is written and every action is printed. Reading the refs and
the pull requests never writes: `--refs-file` / `--prs-file` are the offline
path a seat uses to reproduce a plan, and the live path only reads
(`git ls-remote`, `gh pr list`).

Self-test: offline and total. It drives the pure classifier and planner over
synthetic ref/PR sets -- one arm per rule, the residue, and the two refusal
arms (main scheduled, verdicts not drained). It also has the null control (an
open-PR ref that also matches the merged rule is kept, not deleted) and the
ordering invariant (every tag precedes every delete). No network, no repo.
"""

from __future__ import annotations

import argparse
import json
import re
import stat
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ref_privacy  # noqa: E402  an archive tag never names this host (#2310)
from token_ledger import CLOUD_TELEMETRY_REF  # noqa: E402  the cloud seats' published counts
from toolchain import REF_PREFIX as TOOLCHAIN_PREFIX  # noqa: E402  the stable tools ref's family

SELF = "tools/audit/seat/prune_refs.py"
ARCHIVE_PREFIX = "archive/"
HANDOFF_PREFIX = "handoff/"
VERDICT_PREFIX = "verdict/"
CI_PROBE_PREFIX = "ci-probe/"
MAIN_REF = "main"
CLAUDE_PREFIX = "claude/"
DESIGN_PREFIXES = ("design/", "design-verdict/")
DISPATCH_PREFIX = "dispatch/"
YOUNG_TIP_S = 6 * 3600
YOUNG_DISPATCH_S = 24 * 3600
PUSH_CHUNK = 100
RECEIPT_PREFIX = "refs/prepr-receipts/"
RECEIPT_AGE_S = 24 * 3600
RECEIPT_WINDOW = 64            # commits of `main..<head>` whose trees keep a receipt
RECEIPT_HEAD_PREFIXES = ("fix/", "handoff/", "handoff-wip/")
# `<tree>-<lanes>-<receipt commit>`, anchored on both 40-hex ends.
sys.path.insert(0, str(Path(__file__).resolve().parents[1].parent / "pr"))
from prepr_receipt import NAME_RE as RECEIPT_RE  # noqa: E402  the receipt name has one owner

# Every rule label the classifier can return, and the action each maps to.
KEEP = "keep"
KEEP_SESSION = "keep-live-session"
KEEP_DESIGN = "keep-open-group-design"
KEEP_YOUNG = "keep-young-tip"
DELETE_MERGED = "delete-merged-into-main"
DELETE_HANDOFF_PR = "delete-handoff-pr-merged"
DELETE_CI_PROBE = "delete-ci-probe"
DELETE_PREPR_RECEIPT = "delete-prepr-receipt"
RESIDUE_CLOSED = "residue-closed-pr"
RESIDUE_NONE = "residue-no-pr"
KEEP_NAMED = "keep-named-by-open-pr-or-group"
KEEP_UNPROVEN = "keep-unproven-unmerged"
DELETE_CONTENT_ON_MAIN = "delete-pr-closed-content-on-main"

_KEEP_RULES = {KEEP, KEEP_SESSION, KEEP_DESIGN, KEEP_YOUNG, KEEP_NAMED, KEEP_UNPROVEN}
_DELETE_RULES = {DELETE_MERGED, DELETE_HANDOFF_PR, DELETE_CI_PROBE, DELETE_CONTENT_ON_MAIN}
_RESIDUE_RULES = {RESIDUE_CLOSED, RESIDUE_NONE}


def family_of(name: str) -> str:
    """The branch's first path segment; `handoff/audit-r9-fixplan` -> handoff."""
    return name.split("/", 1)[0]


def archive_tag(name: str) -> str:
    """The archive tag a branch's tip is retagged under.

    `<name>` under the `archive/` namespace, which is the brief's
    `archive/<family>/<name>` because `<name>` already carries the family as
    its first segment. `archive/` is clear of the release `v*` namespace.
    """
    return ARCHIVE_PREFIX + name


def refs_reachable_from_main(main: str) -> set:
    """Every commit reachable from `main`, read from the local objects."""
    out = subprocess.run(["git", "rev-list", main], check=True,
                         capture_output=True, text=True).stdout
    return set(out.split())


def read_refs_file(path: str) -> dict:
    """`git ls-remote --heads` output -> {branch: sha}. The offline arm."""
    refs = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or "refs/heads/" not in line:
                continue
            sha, ref = line.split()[:2]
            refs[ref.split("refs/heads/", 1)[1]] = sha
    return refs


def live_refs(remote: str) -> dict:
    """The live arm: `git ls-remote --heads <remote>` -> {branch: sha}."""
    out = subprocess.run(["git", "ls-remote", "--heads", remote], check=True,
                         capture_output=True, text=True).stdout
    refs = {}
    for line in out.splitlines():
        if "refs/heads/" not in line:
            continue
        sha, ref = line.split()[:2]
        refs[ref.split("refs/heads/", 1)[1]] = sha
    return refs


def index_prs(prs: list) -> dict:
    """branch -> {open, merged, closed} pull-request numbers for that head."""
    index: dict = {}
    for p in prs:
        head = p.get("headRefName")
        if not head:
            continue
        slot = index.setdefault(head, {"open": [], "merged": [], "closed": []})
        state = p.get("state")
        num = p.get("number")
        if state == "OPEN":
            slot["open"].append(num)
        elif state == "MERGED":
            slot["merged"].append(num)
        elif state == "CLOSED":
            slot["closed"].append(num)
    return index


def read_prs_file(path: str) -> list:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _gh_run(argv: list) -> tuple:
    r = subprocess.run(argv, capture_output=True, text=True)
    return r.returncode, r.stdout if r.returncode == 0 else r.stderr


def live_prs(repo: str, limit: int = 10000, run=_gh_run) -> list:
    """Every pull request as `gh pr list --json
    number,state,headRefName,baseRefName,body` shapes it, read over REST: a
    cloud seat's proxy refuses `gh pr list`'s GraphQL.
    `gh_read.read_pages` owns the paging and refuses past `limit` rather than
    truncate; a failed read raises, never an empty list (an empty list reads
    every head as PR-less)."""
    import gh_read
    code, rows, why = gh_read.read_pages(run, f"repos/{repo}/pulls?state=all",
                                         max_pages=-(-limit // gh_read.PER_PAGE))
    if code:
        raise RuntimeError(f"pull requests of {repo} unread: {why}")
    return [{"number": r["number"], "headRefName": r["head"]["ref"],
             "baseRefName": (r.get("base") or {}).get("ref"),
             "body": r.get("body") or "",
             "state": "OPEN" if r["state"] == "open"
             else "MERGED" if r.get("merged_at") else "CLOSED"} for r in rows]


def done_group_branches(roster_path: str) -> frozenset:
    """The branches of the roster's done groups, via `roster_lib`.

    A group recorded `done`/`rca-done` has merged, so its staging branch is
    superseded -- the head that merged is the pull request's. `roster_lib`
    owns both `DONE_STAGES` and `branch_of`, so this reads the same record the
    record beat rows against rather than re-deriving the mapping (#1948).
    """
    import os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import roster_lib
    roster = roster_lib.load_roster_file(roster_path)
    return frozenset(
        roster_lib.branch_of(g)
        for g in roster.get("groups", [])
        if (g.get("resume") or {}).get("stage") in roster_lib.DONE_STAGES)


def open_group_ids(roster_path: str) -> frozenset:
    """The ids of the roster's groups that are not done (`roster_lib.is_open`)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import roster_lib
    return frozenset(roster_lib.open_groups(roster_lib.load_roster_file(roster_path)))


_TOKEN = re.compile(r"[A-Za-z0-9_./+-]+")


def names_in(text: str, names) -> set:
    """The members of `names` that `text` names as a whole token.

    A token is a maximal run of ref-name characters, so `handoff/xt` never
    names `handoff/x`; a trailing `.`/`,`/`-` and a `refs/heads/` or `origin/`
    prefix are peeled, so prose and a fetch refspec both count.
    """
    found = set()
    for tok in _TOKEN.findall(text or ""):
        for t in {tok, tok.rstrip(".,-")}:
            for pre in ("refs/heads/", "origin/"):
                if t.startswith(pre):
                    t = t[len(pre):]
            if t in names:
                found.add(t)
    return found


def named_refs(names, prs_list: list, roster: "dict | None") -> frozenset:
    """The refs an OPEN pull request or a live (not done) roster group names.

    An open pull request names its head, its base (a stacked PR's base dies
    with it) and every ref its body cites; a live group names `branch_of` and
    every ref its record cites (brief, resume, after). Deleting one would cut
    a citation someone still follows, so `classify` keeps it.
    """
    names = set(names)
    out = set()
    for p in prs_list:
        if p.get("state") != "OPEN":
            continue
        out |= {n for n in (p.get("headRefName"), p.get("baseRefName")) if n in names}
        out |= names_in(p.get("body") or "", names)
    if roster:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import roster_lib
        for g in roster_lib.open_groups(roster).values():
            b = roster_lib.branch_of(g)
            if b in names:
                out.add(b)
            out |= names_in(json.dumps(g), names)
    return frozenset(out)


def merge_adds_nothing(main: str, sha: str, git=subprocess.run) -> bool:
    """True when merging `sha` into `main` yields main's own tree.

    The content proof of `--lossless`: whatever the branch's history (a squash,
    a superseded head whose content landed), nothing on it is missing from
    main. A conflict, unrelated histories (an orphan body or brief commit) or
    an unreadable object is no proof, so the ref is kept.
    """
    r = git(["git", "merge-tree", "--write-tree", main, sha],
            capture_output=True, text=True)
    t = git(["git", "rev-parse", main + "^{tree}"], capture_output=True, text=True)
    out = r.stdout.split()
    return (r.returncode == 0 and t.returncode == 0 and bool(out)
            and out[0] == t.stdout.strip())


def proven_rule(name: str, sha: str, slot: dict, main_reachable: set, on_main) -> str:
    """`--lossless`: the deletion rule this ref PROVES, or KEEP_UNPROVEN.

    Two proofs, nothing else: the tip is reachable from main, or a pull request
    from the ref merged or closed and `on_main(sha)` holds (merging it adds
    nothing). An unmerged commit with no such proof is kept, whatever the
    ref's family or age.
    """
    if sha in main_reachable:
        return DELETE_MERGED
    if (slot.get("merged") or slot.get("closed")) and on_main is not None and on_main(sha):
        return DELETE_CONTENT_ON_MAIN
    return KEEP_UNPROVEN


def family_summary(rows: list) -> list:
    """One line per family: refs, deletions, and each keep rule's count."""
    fams: dict = {}
    for _n, _s, fam, rule, action in rows:
        f = fams.setdefault(fam, {"refs": 0, "delete": 0, "keep": {}})
        f["refs"] += 1
        if action == "archive-delete":
            f["delete"] += 1
        else:
            f["keep"][rule] = f["keep"].get(rule, 0) + 1
    return [f"{fam:16} refs={v['refs']:4} delete={v['delete']:4} keep="
            + (",".join(f"{r}:{c}" for r, c in sorted(v["keep"].items())) or "-")
            for fam, v in sorted(fams.items())]


def tip_ages(shas, now: float, git=subprocess.run) -> dict:
    """sha -> committer-date age in seconds, for the shas the local objects hold.

    One `git log --no-walk` per batch of them. A sha the checkout lacks is left
    out, and `classify` then keeps its ref: an age is unknowable, never 0. Git
    exits 128 with no output when ANY sha of a batch is missing, so a batch that
    fails is read again one sha per call: one unfetched tip leaves only itself
    unread, not its whole batch.
    """
    shas = sorted(set(shas))
    out = {}

    def read(batch):
        r = git(["git", "log", "--no-walk=unsorted", "--format=%H %ct", *batch],
                capture_output=True, text=True)
        for line in r.stdout.splitlines():
            h, _, ct = line.partition(" ")
            if ct.isdigit():
                out[h] = max(0.0, now - int(ct))
        return r.returncode

    for i in range(0, len(shas), 500):
        batch = shas[i:i + 500]
        if read(batch) and len(batch) > 1:
            for sha in batch:
                read([sha])
    return out


def classify(name: str, sha: str, prs: dict, main_reachable: set,
             done_branches: frozenset = frozenset(),
             open_groups: frozenset = frozenset(),
             ages: "dict | None" = None, named: frozenset = frozenset()) -> str:
    """The rule that settles one ref. Order is the precedence, not a detail.

    `main`, `cloud-telemetry` and the `toolchain/*` tools ref first, then an open pull request (the keep that dominates), then a
    tip already merged into main, then a handoff ref whose pull request
    merged, then the residue.

    "whose pull request MERGED" has two evidence sources. One is a same-named pull request that
    merged (a seat that opened the PR from the handoff ref). The other is
    the ref being the branch of a roster group the roster records as done --
    the head that merged superseded it even when the PR rode another branch.
    `done_branches` carries the second, from `--roster-file`.

    Between the open-PR keep and the rest sit three more keeps. They are a `claude/*`
    live session branch and a `design/` or `design-verdict/` ref of a group in `open_groups`. The
    third, when `ages` is given, is a tip younger than 6 h, a
    `dispatch/*` tip younger than 24 h, or a tip with no readable age.

    A `ci-probe/*` ref (ci_probe.py's namespace) is deletable once no open pull
    request has it as its head, whatever its tip: the open-PR keep above is the
    only thing that holds one.
    """
    if name in (MAIN_REF, CLOUD_TELEMETRY_REF) or name.startswith(TOOLCHAIN_PREFIX):
        return KEEP                     # telemetry has no other copy; the tools ref is a commit of main by rule: merged, and never deletable
    slot = prs.get(name) or {}
    if slot.get("open"):
        return KEEP
    if name in named:
        return KEEP_NAMED
    if name.startswith(CLAUDE_PREFIX):
        return KEEP_SESSION
    for pre in DESIGN_PREFIXES:
        if name.startswith(pre) and name[len(pre):] in open_groups:
            return KEEP_DESIGN
    if ages is not None:
        age = ages.get(sha)
        limit = YOUNG_DISPATCH_S if name.startswith(DISPATCH_PREFIX) else YOUNG_TIP_S
        if age is None or age < limit:
            return KEEP_YOUNG
    if name.startswith(CI_PROBE_PREFIX):
        return DELETE_CI_PROBE
    if sha in main_reachable:
        return DELETE_MERGED
    if name.startswith(HANDOFF_PREFIX) and (slot.get("merged")
                                            or name in done_branches):
        return DELETE_HANDOFF_PR
    if slot.get("closed") or slot.get("merged"):
        return RESIDUE_CLOSED
    return RESIDUE_NONE


def plan(refs: dict, prs: dict, main_reachable: set, *, archive_scope: str,
         keep_residue: bool, verdicts_drained: bool,
         done_branches: frozenset = frozenset(),
         open_groups: frozenset = frozenset(),
         ages: "dict | None" = None, named: frozenset,
         lossless: bool, on_main=None) -> dict:
    """The ordered action list for a ref set, or raise on a refused plan.

    `named` (`named_refs`) and `lossless` have no default: every caller --
    `main`, `plan_topic`, `closeout.plan_refs` -- states both, so no planner
    of ref deletion can drop the named keep or the lossless rule by omission.

    Returns {"rows": [(name, sha, family, rule, action)], "actions":
    [(verb, arg, sha)]} where verb is "tag" or "delete". Raises ValueError when
    a plan would touch `main` or a `verdict/*` ref that has not drained.
    """
    rows = []
    for name in sorted(refs):
        rule = classify(name, refs[name], prs, main_reachable, done_branches,
                        open_groups, ages, named)
        if lossless and (rule in _DELETE_RULES or rule in _RESIDUE_RULES):
            rule = proven_rule(name, refs[name], prs.get(name) or {},
                               main_reachable, on_main)
        if name == MAIN_REF and rule != KEEP:
            raise ValueError("a plan must never act on main")
        if rule in _RESIDUE_RULES:
            action = "keep" if keep_residue else "archive-delete"
        elif rule in _DELETE_RULES:
            action = "archive-delete"
        else:
            action = "keep"
        if action == "archive-delete" and name.startswith(VERDICT_PREFIX) \
                and not verdicts_drained:
            raise ValueError(
                f"refusing to schedule {name}: the bus watcher reads the "
                f"verdict refs; pass --verdicts-drained once the last verdict "
                f"posts")
        rows.append((name, refs[name], family_of(name), rule, action))

    tags, deletes, untagged = [], [], []
    for name, sha, _fam, rule, action in rows:
        if action != "archive-delete":
            continue
        # A deletion is safe only once its tip is preserved: as a tag (all /
        # orphans) or because the tip already lives in main. `none` archives
        # nothing and therefore deletes nothing -- it is the preview arm.
        if archive_scope == "none":
            continue
        if rule == DELETE_CI_PROBE:
            # a probe ref is throwaway, cited by no brief: deleted without a tag
            deletes.append(("delete", name, sha))
            untagged.append(name)
            continue
        if archive_scope == "all" or sha not in main_reachable:
            # A tag is permanent: one naming this host is refused, plan and all,
            # before anything is written (#2310). The name is not echoed.
            why = ref_privacy.refusal(archive_tag(name))
            if why:
                raise ValueError(f"refusing to archive the tip {sha[:12]}: {why} would publish this host "
                                 f"(#2310); rename or remove that branch by hand")
            tags.append(("tag", archive_tag(name), sha))
        else:
            untagged.append(name)
        deletes.append(("delete", name, sha))
    # THE ORDER IS THE SAFETY: every tag before every delete, so a deletion
    # can never precede the tag that preserves its tip.
    actions = tags + deletes
    return {"rows": rows, "actions": actions, "tags": len(tags),
            "deletes": len(deletes), "untagged": frozenset(untagged)}


def apply_plan(repo: str, actions: list, dry_run: bool) -> list:
    """Create the archive tags, then delete the branches, over the GitHub API.

    The first refused write aborts the rest (the failure is the last entry), so
    a tag that failed is never followed by its delete. The REST DELETE carries
    no precondition, so each delete is preceded by a read of the ref: one that
    no longer sits at the sha the plan read is not deleted (`delete-FAILED
    ... moved`) and the run stops. That narrows the race to one request
    round-trip; `--via push` (the default) closes it with a lease.
    """
    done = []
    for verb, arg, sha in actions:
        if verb == "tag":
            if dry_run:
                done.append(("would-tag", f"{arg}@{sha}"))
                continue
            ref = "refs/tags/" + arg
            r = subprocess.run(
                ["gh", "api", f"repos/{repo}/git/refs", "-f", f"ref={ref}",
                 "-f", f"sha={sha}"], capture_output=True, text=True)
            done.append(("tag", f"{arg}@{sha}") if r.returncode == 0
                        else ("tag-FAILED", f"{arg}: {r.stderr.strip()[:120]}"))
        else:
            if dry_run:
                done.append(("would-delete", f"{arg}@{sha}"))
                continue
            now = subprocess.run(
                ["gh", "api", f"repos/{repo}/git/ref/heads/{arg}", "--jq", ".object.sha"],
                capture_output=True, text=True)
            if now.returncode != 0 or now.stdout.strip() != sha:
                done.append(("delete-FAILED", f"{arg}: moved since the plan read it "
                             f"(planned {sha[:12]}, now {now.stdout.strip()[:12] or 'unreadable'})"))
                return done
            r = subprocess.run(
                ["gh", "api", "-X", "DELETE",
                 f"repos/{repo}/git/refs/heads/{arg}"],
                capture_output=True, text=True)
            done.append(("delete", arg) if r.returncode == 0
                        else ("delete-FAILED", f"{arg}: {r.stderr.strip()[:120]}"))
        if done[-1][0].endswith("FAILED"):
            return done
    return done

class ApplyRefused(RuntimeError):
    """The push arm refused before writing a delete (an unarchived tip)."""


def _chunks(items: list, n: int = PUSH_CHUNK):
    for i in range(0, len(items), n):
        yield items[i:i + n]


def remote_tags(remote: str, git=subprocess.run) -> dict:
    """{tag name: sha} of the remote's `refs/tags/archive/*`, read back."""
    r = git(["git", "ls-remote", "--tags", remote, "refs/tags/archive/*"],
            capture_output=True, text=True)
    if r.returncode != 0:
        raise ApplyRefused(f"cannot read the remote's tags: {r.stderr.strip()[:120]}")
    out = {}
    for line in r.stdout.splitlines():
        sha, _, ref = line.partition("\t")
        if ref and not ref.endswith("^{}"):
            out[ref.split("refs/tags/", 1)[1]] = sha
    return out


def sha_tag(tag: str, sha: str) -> str:
    """The per-sha spelling of an archive tag: the same name with the tip's first
    12 hex digits, for a ref whose plain name already tags a different tip."""
    return f"{tag}.{sha[:12]}"


def apply_plan_push(remote: str, actions: list, dry_run: bool,
                    untagged: frozenset = frozenset(), chunk: int = PUSH_CHUNK,
                    git=subprocess.run) -> list:
    """Create the archive tags, then delete the branches, by `git push`.

    Tags go first as `<sha>:refs/tags/<tag>` refspecs, `chunk` to a push; the
    remote's tags are then read back; only then do the deletes go, in the same
    chunks. The first refused push aborts the rest (the failure is the last
    entry). A delete whose ref has no tag at its own sha on the remote -- and
    is not in `untagged`, the names the plan itself deletes untagged -- raises
    ApplyRefused before ANY delete is written. Each delete is leased
    (`--force-with-lease=refs/heads/<name>:<planned sha>`) and each delete
    chunk is `--atomic`: a ref that moved after the plan read it is not
    deleted. Its whole chunk is refused (`delete-FAILED`) and the rest
    aborts, so no ref is ever deleted at a tip other than the one archived.
    A tag name the remote already holds at ANOTHER sha (a lease refusal moved
    the ref after its tag went up, or the name was reused) is not retargeted and
    not refused. The new tip is archived under `sha_tag` and the old tag stays.
    The delete check accepts either spelling. Zero GitHub API calls.
    """
    tags = [(a, s) for v, a, s in actions if v == "tag"]
    deletes = [(a, s) for v, a, s in actions if v == "delete"]
    if any(a == MAIN_REF for a, _ in deletes):
        raise ApplyRefused("a plan must never delete main")
    done = []
    if dry_run:
        return ([("would-tag", f"{a}@{s}") for a, s in tags]
                + [("would-delete", f"{a}@{s}") for a, s in deletes])

    def push(args: list) -> "str | None":
        r = git(["git", "push", "-q", remote, *args], capture_output=True, text=True)
        return None if r.returncode == 0 else (r.stderr.strip()[:160] or "push refused")

    if tags:
        held = remote_tags(remote, git)
        tags = [(sha_tag(a, s) if held.get(a, s) != s else a, s) for a, s in tags]
    for part in _chunks(tags, chunk):
        err = push([f"{s}:refs/tags/{a}" for a, s in part])
        if err:
            done.append(("tag-FAILED", f"chunk of {len(part)} from {part[0][0]}: {err}"))
            return done
        done += [("tag", f"{a}@{s}") for a, s in part]
    have = remote_tags(remote, git) if tags or deletes else {}
    missing = [n for n, s in deletes
               if n not in untagged
               and s not in (have.get(archive_tag(n)), have.get(sha_tag(archive_tag(n), s)))]
    if missing:
        raise ApplyRefused(f"{len(missing)} ref(s) to delete lack their archive tag at "
                           f"the same sha on the remote, first {missing[0]}; nothing deleted")
    for part in _chunks(deletes, chunk):
        err = push(["--atomic", *[f"--force-with-lease=refs/heads/{n}:{s}" for n, s in part],
                    "--delete", *[f"refs/heads/{n}" for n, _ in part]])
        if err:
            done.append(("delete-FAILED", f"chunk of {len(part)} from {part[0][0]}: {err}"))
            return done
        done += [("delete", n) for n, _ in part]
    return done


# --prepr-receipts: the receipt namespace's lifecycle (no archive tag).

def receipt_parse(name: str):
    """`<T>-<lanes>-<R>` -> (T, lanes, R), or None for any other name (the legacy
    two-part `<40hex>-code+closures` among them)."""
    m = RECEIPT_RE.fullmatch(name)
    return m.groups() if m else None


def classify_receipt(name: str, live_trees: frozenset, age: "float | None") -> str:
    """KEEP or DELETE_PREPR_RECEIPT for one `refs/prepr-receipts/<name>`.

    Deleted only when BOTH hold: its tree covers no live head (the first
    RECEIPT_WINDOW commits of `main..<head>`), and it is over 24 h old. An age
    that cannot be read is not old. A name that does not parse in the three-part
    form (the legacy refs) is a candidate for coverage never, so it goes by age
    alone: its tree can never cover.
    """
    parts = receipt_parse(name)
    if parts is not None and parts[0] in live_trees:
        return KEEP
    if age is None or age < RECEIPT_AGE_S:
        return KEEP
    return DELETE_PREPR_RECEIPT


def live_receipt_trees(heads: dict, main: str, git=subprocess.run) -> frozenset:
    """The trees of the first RECEIPT_WINDOW commits of `main..<sha>` per head sha.

    A head the checkout lacks is fetched by sha; one still unreadable raises
    ValueError, because coverage cannot be judged without it.
    """
    trees: set = set()
    for name, sha in sorted(heads.items()):
        cmd = ["git", "log", f"-{RECEIPT_WINDOW}", "--format=%T", f"{main}..{sha}"]
        r = git(cmd, capture_output=True, text=True)
        if r.returncode:
            git(["git", "fetch", "-q", "--no-tags", "origin", sha], capture_output=True, text=True)
            r = git(cmd, capture_output=True, text=True)
        if r.returncode:
            raise ValueError(f"head {name} unreadable; no receipt judged")
        trees.update(r.stdout.split())
    return frozenset(trees)


def prune_receipts(remote: str, main: str, refs: dict, prs: dict, now: float,
                   dry_run: bool, chunk: int = PUSH_CHUNK, git=subprocess.run) -> list:
    """Delete the dead, old receipt refs of `remote`, leased and chunked.

    `refs` is {branch: sha}, `prs` the `index_prs` map: the heads judged are
    the open-PR branches and the fix/, handoff/, handoff-wip/ branches. Each
    delete is `--force-with-lease` at the sha read and each chunk `--atomic`;
    the first refusal aborts the rest. Returns [(verb, detail)].
    """
    out = git(["git", "ls-remote", remote, RECEIPT_PREFIX + "*"], check=True,
              capture_output=True, text=True).stdout
    receipts = {}
    for line in out.splitlines():
        sha, ref = line.split()[:2]
        receipts[ref[len(RECEIPT_PREFIX):]] = sha
    heads = {n: s for n, s in refs.items()
             if n.startswith(RECEIPT_HEAD_PREFIXES) or (prs.get(n) or {}).get("open")}
    live = live_receipt_trees(heads, main, git)
    ages = tip_ages(receipts.values(), now, git)
    missing = [s for s in set(receipts.values()) if s not in ages]
    if missing:                                 # unfetched receipt commits: try once
        for i in range(0, len(missing), 100):
            git(["git", "fetch", "-q", "--no-tags", remote, *missing[i:i + 100]],
                capture_output=True, text=True)
        ages = tip_ages(receipts.values(), now, git)
    doomed = [(n, s) for n, s in sorted(receipts.items())
              if classify_receipt(n, live, ages.get(s)) == DELETE_PREPR_RECEIPT]
    if dry_run:
        return [("would-delete", RECEIPT_PREFIX + n) for n, _ in doomed]
    done = []
    for part in _chunks(doomed, chunk):
        r = git(["git", "push", "-q", remote, "--atomic",
                 *[f"--force-with-lease={RECEIPT_PREFIX}{n}:{s}" for n, s in part],
                 "--delete", *[RECEIPT_PREFIX + n for n, _ in part]],
                capture_output=True, text=True)
        if r.returncode:
            done.append(("delete-FAILED", f"chunk of {len(part)} from {part[0][0]}: "
                         f"{r.stderr.strip()[:160] or 'push refused'}"))
            return done
        done += [("delete", RECEIPT_PREFIX + n) for n, _ in part]
    return done


# --topic: one topic's refs, archived-then-deleted, or refused whole.

def topic_matches(name: str, topic: str) -> bool:
    """handoff/T, handoff-body/T, handoff*/T-rN, and dispatch/*T* (a `-T` suffix)."""
    fam, _, tail = name.partition("/")
    rn = re.compile(r"(?:^|-)" + re.escape(topic) + r"(?:-r\d+)?$")
    if fam.startswith("handoff"):
        return bool(re.fullmatch(re.escape(topic) + r"(?:-r\d+)?", tail))
    return fam == "dispatch" and bool(rn.search(tail))


def cherry_plus(main: str, sha: str, git=subprocess.run) -> bool:
    """True when `git cherry <main> <sha>` has a `+` line (content not on main)."""
    r = git(["git", "cherry", main, sha], capture_output=True, text=True)
    if r.returncode != 0:
        return True     # unreadable is not on main
    return any(line.startswith("+") for line in r.stdout.splitlines())


def plan_topic(refs: dict, prs: dict, topic: str, main: str,
               main_reachable: set, git=subprocess.run, *, named: frozenset) -> dict:
    """The plan for one topic, or ValueError naming why it is refused.

    Refused whole -- nothing scheduled -- when no ref carries the topic, when
    any of its refs has an open pull request or is `named` (`named_refs`), or
    when any tip has a `+` cherry line against `main`. Otherwise every topic
    ref is archived, then deleted.
    """
    mine = {n: s for n, s in refs.items() if n != MAIN_REF and topic_matches(n, topic)}
    if not mine:
        raise ValueError(f"no ref carries the topic {topic!r}")
    opened = sorted(n for n in mine if (prs.get(n) or {}).get("open"))
    if opened:
        raise ValueError(f"topic {topic!r} has an open pull request on {opened[0]}")
    cited = sorted(set(mine) & set(named))
    if cited:
        raise ValueError(f"topic {topic!r} has {cited[0]} named by an open pull "
                         f"request or a live group")
    # only a code ref (`handoff/`, `-rN`) is content-checked: a handoff-body or
    # dispatch ref is an orphan commit carrying a body or brief, never a patch
    ahead = sorted(n for n, s in mine.items()
                   if n.startswith(HANDOFF_PREFIX) and s not in main_reachable
                   and cherry_plus(main, s, git))
    if ahead:
        raise ValueError(f"topic {topic!r} is not on main: {ahead[0]} has a '+' "
                         f"cherry line ({len(ahead)} ref(s))")
    # nothing is named and every code ref is proved on main above: the plan
    # below only orders the archive tags before the deletes
    p = plan(mine, {}, set(), archive_scope="all", keep_residue=False,
             verdicts_drained=False, named=frozenset(), lossless=False)
    # every topic ref was proved on main above, so each is archive-delete
    # whatever rule the classifier gave it
    p["rows"] = [(n, s, f, r, "archive-delete") for n, s, f, r, _a in p["rows"]]
    return p


# ---------------------------------------------------------------------------
# self-test: the classifier, the planner, the precedence and the order.

def _check(tag: str, cond: bool, results: list) -> None:
    results.append((tag, bool(cond)))


def _self_test_keeps(results: list) -> None:
    """The keep guards and the topic matcher (pure)."""
    reachable = {"a" * 40}
    merged, orphan = "a" * 40, "b" * 40
    _check("a claude/* ref with a main-reachable tip is kept",
           classify("claude/audit-x", merged, {}, reachable) == KEEP_SESSION, results)
    _check("null: the same tip on a fix/ ref is deleted",
           classify("fix/audit-x", merged, {}, reachable) == DELETE_MERGED, results)
    og = frozenset({"R10-NOT-STARTED"})
    _check("a design/ ref of a not-done group is kept",
           classify("design/R10-NOT-STARTED", orphan, {}, reachable, frozenset(), og)
           == KEEP_DESIGN, results)
    _check("a design-verdict/ ref of a not-done group is kept",
           classify("design-verdict/R10-NOT-STARTED", orphan, {}, reachable,
                    frozenset(), og) == KEEP_DESIGN, results)
    _check("null: the same design/ ref of a done group is still deleted",
           classify("design/R10-DONE", orphan, {}, reachable, frozenset(), og)
           == RESIDUE_NONE, results)
    _check("cloud-telemetry is kept with no pull request, merged or not: the seats' published counts live there alone",
           [classify("cloud-telemetry", s, {}, reachable, ages={s: 7 * 86400.0}) for s in (merged, "f" * 40)]
           == [KEEP, KEEP], results)
    _check("null control: a name that only resembles cloud-telemetry is not kept by that rule",
           KEEP not in [classify(n, merged, {}, reachable) for n in ("cloud-telemetry-2", "x/cloud-telemetry")], results)
    _check("toolchain/stable, always a commit of main, is kept: the merged-ref rule would delete the tools ref",
           classify("toolchain/stable", merged, {}, reachable, ages={merged: 7 * 3600.0}) == KEEP, results)
    _check("null: a merged ref that only resembles the prefix is still deleted",
           [classify(n, merged, {}, reachable) for n in ("toolchain", "toolchains/stable", "fix/toolchain/stable")]
           == [DELETE_MERGED] * 3, results)
    ages = {orphan: 5 * 3600.0, merged: 7 * 3600.0}
    _check("a tip younger than 6 h is kept",
           classify("fix/y", orphan, {}, reachable, ages=ages) == KEEP_YOUNG, results)
    _check("null: a tip older than 6 h is deleted",
           classify("fix/y", merged, {}, reachable, ages=ages) == DELETE_MERGED, results)
    _check("a dispatch/* tip of 7 h is kept (24 h guard)",
           classify("dispatch/fixer-t", merged, {}, reachable, ages=ages) == KEEP_YOUNG,
           results)
    _check("null: a dispatch/* tip of 25 h is deleted",
           classify("dispatch/fixer-t", merged, {}, reachable,
                    ages={merged: 25 * 3600.0}) == DELETE_MERGED, results)
    _check("a tip whose age is unreadable is kept, never read as 0-or-old",
           classify("fix/y", merged, {}, reachable, ages={}) == KEEP_YOUNG, results)
    _check("no ages given disables the guard (the offline arm)",
           classify("fix/y", merged, {}, reachable, ages=None) == DELETE_MERGED, results)
    _check("the open-PR keep dominates the session keep",
           classify("claude/x", merged, {"claude/x": {"open": [1]}}, reachable) == KEEP,
           results)
    for name, topic, want in (("handoff/t", "t", True), ("handoff-body/t", "t", True),
                              ("handoff/t-r2", "t", True), ("handoff-body/t-r12", "t", True),
                              ("dispatch/fixer-t", "t", True), ("dispatch/t", "t", True),
                              ("handoff/xt", "t", False), ("handoff/t-other", "t", False),
                              ("fix/t", "t", False), ("dispatch/fixer-xt", "t", False)):
        _check(f"topic {topic!r} {'matches' if want else 'skips'} {name}",
               topic_matches(name, topic) is want, results)


def _self_test_cli(results: list) -> None:
    """`main()` over --refs-file/--prs-file/--roster-file: the CLI wiring."""
    import contextlib
    import io
    import shutil
    import tempfile
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import roster_lib
    g = {"group": "G-LIVE-CLI", "resume": {"stage": "not-started"},
         "brief": "after it, read dispatch/other."}
    own = roster_lib.branch_of(g)
    _check("named_refs: a live group's composed branch and a ref its brief cites, apart",
           named_refs({own, "dispatch/other", "fix/b"}, [], {"groups": [g]})
           == {own, "dispatch/other"}, results)
    d = Path(tempfile.mkdtemp(prefix="prune_refs_cli."))
    (d / "refs").write_text(f"{'c' * 40}\trefs/heads/dispatch/cited\n"
                            f"{'d' * 40}\trefs/heads/fix/orphan\n")
    (d / "prs").write_text(json.dumps([{"number": 1, "state": "OPEN", "headRefName": "fix/h",
                                        "baseRefName": "main",
                                        "body": "rides on `dispatch/cited`"}]))
    (d / "roster").write_text(json.dumps({"groups": []}))
    files = ["--refs-file", str(d / "refs"), "--prs-file", str(d / "prs")]
    saved = globals()["refs_reachable_from_main"]
    globals()["refs_reachable_from_main"] = lambda _m: set()   # no checkout read

    def run(*argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = main([*files, *argv])
        return rc, out.getvalue(), err.getvalue()
    try:
        rc, out, _e = run("--json")
        acts = {r["ref"]: (r["rule"], r["action"]) for r in json.loads(out)["rows"]}
        _check("cli: a ref an open PR's body cites is kept by main()'s named keep",
               rc == 0 and acts["dispatch/cited"] == (KEEP_NAMED, "keep"), results)
        _check("null: the uncited residue ref is archive-deleted in the same run",
               acts["fix/orphan"] == (RESIDUE_NONE, "archive-delete"), results)
        rc, out, _e = run()
        lines = out.splitlines()
        _check("cli: one summary line per family, deletions counted",
               f"{'dispatch':16} refs=   1 delete=   0 keep={KEEP_NAMED}:1" in lines
               and f"{'fix':16} refs=   1 delete=   1 keep=-" in lines, results)
        rc, _o, err = run("--topic", "cited")
        _check("cli: --topic refuses a topic whose ref an open PR's body cites",
               rc == 2 and "named by an open pull request" in err, results)
        rc, _o, err = run("--lossless")
        _check("cli: --lossless without --roster-file refuses (rc 2)",
               rc == 2 and "REFUSED: --lossless needs --roster-file" in err, results)
        rc, out, _e = run("--lossless", "--roster-file", str(d / "roster"), "--json")
        acts = {r["ref"]: r["action"] for r in json.loads(out)["rows"]}
        _check("null: with --roster-file, --lossless runs and keeps the unproven ref",
               rc == 0 and acts["fix/orphan"] == "keep", results)
        (d / "prs").write_text(json.dumps([{"number": 1, "state": "OPEN",
                                            "headRefName": "fix/h", "body": ""}]))
        rc, out, _e = run("--topic", "cited")
        _check("null: uncited, the same --topic plans the ref (dry run, rc 0)",
               rc == 0 and "would-delete   dispatch/cited@" in out, results)
    finally:
        globals()["refs_reachable_from_main"] = saved
        shutil.rmtree(d, ignore_errors=True)


def _self_test_lossless(results: list) -> None:
    """--lossless proofs, the named-ref keep and the token matcher (pure)."""
    in_main, orphan = "a" * 40, "b" * 40
    reach = {in_main}
    yes, no = (lambda _s: True), (lambda _s: False)
    for slot, on_main, want, why in (
            ({}, yes, DELETE_MERGED, "a tip in main proves alone"),
            ({"closed": [1]}, yes, DELETE_CONTENT_ON_MAIN, "a closed PR with content on main proves"),
            ({"merged": [1]}, yes, DELETE_CONTENT_ON_MAIN, "a merged PR with content on main proves"),
            ({"closed": [1]}, no, KEEP_UNPROVEN, "null: a closed PR whose content is not on main keeps"),
            ({}, yes, KEEP_UNPROVEN, "null: content on main with no PR keeps"),
            ({"merged": [1]}, None, KEEP_UNPROVEN, "no content reader is no proof")):
        sha = in_main if why.startswith("a tip") else orphan
        _check(f"proven_rule: {why}", proven_rule("fix/x", sha, slot, reach, on_main) == want,
               results)
    refs = {"main": in_main, "handoff/x": orphan, "ci-probe/p": orphan, "fix/m": in_main}
    pl = plan(refs, {"handoff/x": {"merged": [2]}}, reach, archive_scope="all",
              keep_residue=False, verdicts_drained=False, lossless=True, on_main=no, named=frozenset())
    acts = {n: a for n, _s, _f, _r, a in pl["rows"]}
    _check("lossless: an unmerged handoff ref of a merged PR and a ci-probe ref are kept",
           acts["handoff/x"] == "keep" and acts["ci-probe/p"] == "keep", results)
    _check("lossless: the tip in main still deletes, main never acts",
           acts["fix/m"] == "archive-delete" and acts["main"] == "keep", results)
    pd = plan(refs, {"handoff/x": {"merged": [2]}}, reach, archive_scope="all",
              keep_residue=False, verdicts_drained=False, named=frozenset(), lossless=False)
    _check("null control: the default plan deletes both of those refs",
           all(r[4] == "archive-delete" for r in pd["rows"] if r[0] in ("handoff/x", "ci-probe/p")),
           results)
    names = {"handoff/x", "handoff/x-r2", "dispatch/a", "fix/b", "main"}
    _check("names_in: backticked, refspec, origin/ and sentence-final forms",
           names_in("see `handoff/x`, fetch refs/heads/dispatch/a; origin/fix/b.", names)
           == {"handoff/x", "dispatch/a", "fix/b"}, results)
    _check("null: names_in never matches a prefix or a longer name",
           names_in("handoff/xt handoff/x-r22 fix/bb", names) == set(), results)
    prs = [{"state": "OPEN", "headRefName": "fix/b", "baseRefName": "handoff/x-r2",
            "body": "rides on dispatch/a"},
           {"state": "CLOSED", "headRefName": "handoff/x", "baseRefName": "main",
            "body": "dispatch/a"}]
    roster = {"groups": [
        {"group": "G-LIVE", "resume": {"stage": "not-started", "branch": "handoff/x"}},
        {"group": "G-DONE", "resume": {"stage": "done", "branch": "main"},
         "brief": "fix/b"}]}
    _check("named_refs: an open PR's head, base and body cite",
           named_refs(names, prs, None) == {"fix/b", "handoff/x-r2", "dispatch/a"}, results)
    _check("named_refs: a live group's branch; a done group and a closed PR name nothing",
           named_refs(names, prs[1:], roster) == {"handoff/x"}, results)
    _check("classify: a named ref keeps, even with its tip in main",
           classify("fix/m", in_main, {}, reach, named=frozenset({"fix/m"})) == KEEP_NAMED,
           results)
    _check("null: the same ref unnamed deletes",
           classify("fix/m", in_main, {}, reach) == DELETE_MERGED, results)


STUB_MODE = 0o700  # owner only; PATH lookup of `gh` needs the owner's execute bit


def _wide_bits(mode: int) -> int:
    """The group/other permission bits of `mode` (what CodeQL py/overly-permissive-file reads)."""
    return stat.S_IMODE(mode) & 0o077


def _write_stub(path: str, text: str, mode: int) -> None:
    """Create a stub file exclusively with `mode`, never widened by a later chmod."""
    import os
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
    with os.fdopen(fd, "w") as fh:
        fh.write(text)


def _self_test_derived(results: list) -> None:
    """Which branches go is read off the DERIVED roster: a `done` no carry
    proves is an open group, so its branch is kept and named."""
    import contextlib
    import io
    import tempfile
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import roster_lib
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tests"))
    from throwaway_git import throwaway_git_init
    with tempfile.TemporaryDirectory(prefix="prune_refs_derived.") as td:
        d = Path(td)

        def g(*a):
            return subprocess.run(["git", "-C", td, "-c", "user.name=t", "-c", "user.email=t@t", *a],
                                  capture_output=True, text=True, check=True, env=env).stdout.strip()

        env = throwaway_git_init(td, "-q", "-b", "main")
        (d / "a.py").write_text("a")
        g("add", "a.py")
        g("commit", "-qm", "a")
        sha = g("rev-parse", "HEAD")
        g("update-ref", "refs/remotes/origin/main", "main")
        groups = [{"group": f"R13-{n}", "files": ["a.py"], "carry": carry,
                   "resume": {"stage": "done", "branch": f"handoff/{n.lower()}"}}
                  for n, carry in (("PROVEN", [f"c [implemented: {sha}]"]), ("UNPROVEN", []))]
        roster = d / f"wave-r{roster_lib.DERIVED_DONE_ROUND}-groups.json"
        roster.write_text(json.dumps({"groups": groups}))
        got = done_group_branches(str(roster))
        _check("derived roster: only a proven group's branch is a done branch",
               got == {"handoff/proven"}, results)
        (d / "refs").write_text("".join(f"{sha}\trefs/heads/handoff/{n}\n" for n in ("proven", "unproven")))
        (d / "prs").write_text("[]")
        seen: dict = {}

        def spy(*_a, **kw):
            seen.update(kw)
            raise ValueError("seen")

        saved = globals()["plan"], globals()["refs_reachable_from_main"]
        globals()["plan"], globals()["refs_reachable_from_main"] = spy, lambda _m: set()
        try:
            with contextlib.redirect_stderr(io.StringIO()):
                main(["--refs-file", str(d / "refs"), "--prs-file", str(d / "prs"),
                      "--roster-file", str(roster)])
        finally:
            globals()["plan"], globals()["refs_reachable_from_main"] = saved
        _check("derived roster: main names an unproven group's branch, not a proven one's",
               seen.get("named") == {"handoff/unproven"}, results)


def _self_test_git(results: list) -> None:
    """The push arm and --topic against a throwaway bare remote (tests/throwaway_git.py)."""
    import os
    import tempfile
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tests"))
    from throwaway_git import throwaway_git_init, throwaway_git_env
    root = tempfile.mkdtemp(prefix="prune_refs_selftest.")
    origin, seat, bindir = (os.path.join(root, n) for n in ("origin.git", "seat", "bin"))
    throwaway_git_init(origin, "-q", "--bare")
    env = throwaway_git_init(seat, "-q", "-b", "main")
    os.makedirs(bindir)
    ghlog = os.path.join(root, "gh.log")

    def g(*a, check=True):
        r = subprocess.run(["git", *a], cwd=seat, env=env, capture_output=True, text=True)
        if check and r.returncode:
            raise RuntimeError(r.stderr)
        return r.stdout.strip()

    def runner(argv, **kw):
        runner.calls.append(list(argv))
        return subprocess.run(argv, cwd=seat, env=env, **kw)
    runner.calls = []

    def commit(fname, text, msg):
        with open(os.path.join(seat, fname), "w") as fh:
            fh.write(text)
        g("add", fname)
        g("commit", "-q", "-m", msg)
        return g("rev-parse", "HEAD")

    g("remote", "add", "origin", origin)
    base = commit("base", "0\n", "base")
    # same change twice, different commits: a branch tip not in main, but no '+' line
    g("checkout", "-q", "-b", "t-ok", base)
    ok_tip = commit("a", "1\n", "topic copy")
    g("checkout", "-q", "main")
    commit("a", "1\n", "main copy")
    g("checkout", "-q", "-b", "t-plus", base)
    plus_tip = commit("only-here", "x\n", "unique")
    g("checkout", "-q", "main")
    g("push", "-q", "origin", "main",
      f"{ok_tip}:refs/heads/handoff/t-ok", f"{ok_tip}:refs/heads/handoff-body/t-ok",
      f"{ok_tip}:refs/heads/dispatch/fixer-t-ok", f"{plus_tip}:refs/heads/handoff/t-plus",
      f"{plus_tip}:refs/heads/handoff-body/t-plus",
      f"{ok_tip}:refs/heads/handoff/t-open")
    for i in range(5):
        g("push", "-q", "origin", f"{base}:refs/heads/fix/n{i}")
    main_reach = set(g("rev-list", "main").split())

    def heads():
        return {ln.split()[1].split("refs/heads/", 1)[1]: ln.split()[0]
                for ln in g("ls-remote", "--heads", origin).splitlines()}

    ghstub = os.path.join(bindir, "gh")
    # a ref read (`git/ref/heads/...`) answers GH_STUB_SHA; every call exits GH_STUB_RC
    _write_stub(ghstub, f'#!/bin/sh\necho "$@" >> {ghlog}\n'
                'case "$*" in *git/ref/heads/*) echo "${GH_STUB_SHA:-}";; esac\n'
                'exit ${GH_STUB_RC:-1}\n', STUB_MODE)
    _check("the gh stub has no group/other permission bits",
           not _wide_bits(os.stat(ghstub).st_mode), results)
    _check("null: the same check reads a 0o755 mode as wide (and 0o700 as private)",
           _wide_bits(0o100755) and not _wide_bits(0o100700), results)
    saved_path = os.environ["PATH"]
    os.environ["PATH"] = bindir + os.pathsep + saved_path

    def gh_calls():
        return len(open(ghlog).read().splitlines()) if os.path.exists(ghlog) else 0

    def gh_writes(start):
        """The tag creations and ref deletions logged after the first `start` calls."""
        lines = open(ghlog).read().splitlines()[start:] if os.path.exists(ghlog) else []
        return sum(1 for ln in lines if "-X DELETE" in ln or "ref=refs/tags/" in ln)

    try:
        # --topic: a topic fully on main is archived, then deleted
        before = heads()
        topic_prs = {"handoff/t-open": {"open": [3]}}
        p = plan_topic(before, {}, "t-ok", "main", main_reach, runner, named=frozenset())
        _check("topic on main: plans its handoff, body and dispatch refs, tags first",
               p["tags"] == 3 and p["deletes"] == 3 and
               [a[0] for a in p["actions"]] == ["tag"] * 3 + ["delete"] * 3, results)
        dry = apply_plan_push("origin", p["actions"], True, p["untagged"], git=runner)
        _check("a dry run writes nothing (remote refs unchanged, no push issued)",
               heads() == before and not any("push" in c for c in runner.calls)
               and all(v.startswith("would-") for v, _d in dry), results)
        done = apply_plan_push("origin", p["actions"], False, p["untagged"], chunk=2, git=runner)
        after = heads()
        _check("the topic's refs are gone after the push arm",
               not any(topic_matches(n, "t-ok") for n in after) and "main" in after, results)
        _check("every archive tag exists at the ref's own sha",
               all(remote_tags(origin).get(archive_tag(n)) == before[n]
                   for n in before if topic_matches(n, "t-ok")), results)
        pushes = [c for c in runner.calls if c[:2] == ["git", "push"] and "-q" in c]
        kinds = ["del" if "--delete" in c else "tag" for c in pushes]
        _check("chunk of 2: 2 tag pushes then 2 delete pushes, tags before deletes",
               kinds == ["tag", "tag", "del", "del"], results)
        _check("0 gh calls in the push arm (the gh stub fails on any call)",
               gh_calls() == 0 and all(not v.endswith("FAILED") for v, _d in done), results)
        _check("a handoff-body ref's own unique content is not a cherry refusal",
               not cherry_plus("main", ok_tip, runner)
               and plan_topic({"handoff/t-ok": ok_tip, "handoff-body/t-ok": plus_tip},
                              {}, "t-ok", "main", main_reach, runner,
                              named=frozenset())["deletes"] == 2,
               results)
        _check("a topic with a '+' cherry line is refused and nothing is touched",
               _refused(lambda: plan_topic(heads(), {}, "t-plus", "main", main_reach, runner,
                                           named=frozenset()),
                        "not on main") and heads() == after, results)
        _check("null: the refusal reads the cherry, not the name (t-ok passed above)",
               cherry_plus("main", plus_tip, runner) and not cherry_plus("main", ok_tip, runner),
               results)
        _check("a topic with an open PR is refused",
               _refused(lambda: plan_topic(heads(), topic_prs, "t-open", "main", main_reach,
                                           runner, named=frozenset()), "open pull request"), results)
        _check("a topic with a ref an open PR or live group names is refused, nothing touched",
               _refused(lambda: plan_topic(after, {}, "t-plus", "main", main_reach, runner,
                                           named=frozenset({"handoff/t-plus"})), "named by")
               and heads() == after, results)
        _check("a topic with no ref is refused",
               _refused(lambda: plan_topic(heads(), {}, "nope", "main", main_reach, runner,
                                           named=frozenset()),
                        "no ref"), results)

        # the push arm refuses a delete whose tag is missing, before any delete
        refs = heads()
        victim = "fix/n0"
        only_delete = [("delete", victim, refs[victim])]
        _check("a ref to delete lacking its archive tag refuses; nothing deleted",
               _refused(lambda: apply_plan_push("origin", only_delete, False, git=runner),
                        "lack their archive tag", ApplyRefused) and victim in heads(), results)
        _check("null: the same delete listed untagged by the plan proceeds",
               apply_plan_push("origin", only_delete, False, frozenset({victim}),
                               git=runner) == [("delete", victim)]
               and victim not in heads(), results)
        # the first refused tag push aborts the rest: no later chunk, no delete
        refs = heads()
        acts = [("tag", "archive/fix/n1", refs["fix/n1"]), ("tag", "archive/fix/n2", refs["fix/n2"]),
                ("delete", "fix/n1", refs["fix/n1"]), ("delete", "fix/n2", refs["fix/n2"])]

        def refusing(argv, **kw):
            if "push" in argv and any("refs/tags/" in a for a in argv):
                return subprocess.CompletedProcess(argv, 1, "", "refused")
            return runner(argv, **kw)
        out = apply_plan_push("origin", acts, False, chunk=1, git=refusing)
        _check("the first refused tag push aborts: no later chunk, no delete",
               out[-1][0] == "tag-FAILED" and len(out) == 1
               and "fix/n1" in heads() and "fix/n2" in heads(), results)
        # a tag already on the remote at a DIFFERENT sha is not retargeted and not refused:
        # the new tip is archived under its per-sha name, the old tag stays
        g("push", "-q", "origin", f"{plus_tip}:refs/tags/archive/fix/n1")
        out = apply_plan_push("origin", acts, False, chunk=1, git=runner)
        have = remote_tags(origin)
        _check("a tag held at another sha: the tip is archived under its per-sha name, then deleted",
               ("tag", f"{sha_tag('archive/fix/n1', refs['fix/n1'])}@{refs['fix/n1']}") in out
               and have.get(sha_tag("archive/fix/n1", refs["fix/n1"])) == refs["fix/n1"]
               and "fix/n1" not in heads() and "fix/n2" not in heads(), results)
        _check("...and the old tag is left at the old sha; the other tag keeps its plain name",
               have.get("archive/fix/n1") == plus_tip
               and have.get("archive/fix/n2") == refs["fix/n2"], results)
        _check("main is never deletable by the push arm",
               _refused(lambda: apply_plan_push("origin", [("delete", "main", base)], False,
                                                git=runner), "never delete main", ApplyRefused),
               results)

        # a ref that moves after the plan read it: the lease refuses its delete
        # (#3085 verdict). fix/n3 and fix/n4 share one delete chunk; fix/n3 is
        # advanced past the planned sha after its tag is on the remote.
        refs = heads()
        lease = [("tag", "archive/fix/n3", refs["fix/n3"]), ("tag", "archive/fix/n4", refs["fix/n4"]),
                 ("delete", "fix/n3", refs["fix/n3"]), ("delete", "fix/n4", refs["fix/n4"])]
        g("checkout", "-q", "-b", "moved", base)
        moved_tip = commit("moved", "m\n", "pushed after the plan was read")
        g("checkout", "-q", "main")
        g("push", "-q", "origin", f"{moved_tip}:refs/heads/fix/n3")
        out = apply_plan_push("origin", lease, False, git=runner)
        _check("a ref moved after the plan read is not deleted: delete-FAILED, its new tip stays",
               out[-1][0] == "delete-FAILED" and heads().get("fix/n3") == moved_tip, results)
        _check("the moved ref's chunk is refused whole (atomic): its unmoved partner stays too",
               heads().get("fix/n4") == refs["fix/n4"]
               and not any(v == "delete" for v, _d in out), results)
        # the re-plan at the moved tip: its plain tag name is held at the old sha
        re_plan = [("tag", "archive/fix/n3", moved_tip), ("delete", "fix/n3", moved_tip)]
        out = apply_plan_push("origin", re_plan, False, git=runner)
        _check("a re-plan after a lease refusal archives the moved tip under a per-sha tag and deletes",
               out == [("tag", f"{sha_tag('archive/fix/n3', moved_tip)}@{moved_tip}"), ("delete", "fix/n3")]
               and "fix/n3" not in heads()
               and remote_tags(origin).get("archive/fix/n3") == refs["fix/n3"]
               and remote_tags(origin).get(sha_tag("archive/fix/n3", moved_tip)) == moved_tip, results)
        _check("null: the unmoved ref, planned alone at its live tip, archives and deletes",
               apply_plan_push("origin", lease[1:2] + lease[3:], False, git=runner)
               == [("tag", f"archive/fix/n4@{refs['fix/n4']}"), ("delete", "fix/n4")]
               and "fix/n4" not in heads()
               and remote_tags(origin).get("archive/fix/n4") == refs["fix/n4"], results)

        # the gh-api arm: a read-back of the ref at delete time, and abort on a refusal
        os.environ["GH_STUB_RC"] = "0"
        os.environ["GH_STUB_SHA"] = "f" * 40
        start = gh_calls()
        out = apply_plan("o/r", [("tag", "archive/q", base), ("delete", "q", base)], False)
        _check("gh-api arm: a ref read at another sha than planned is not deleted",
               out[-1][0] == "delete-FAILED" and "moved" in out[-1][1]
               and gh_writes(start) == 1, results)
        os.environ["GH_STUB_RC"] = "1"
        start = gh_calls()
        out = apply_plan("o/r", [("tag", "archive/q", base), ("delete", "q", base)], False)
        _check("gh-api arm: a refused tag aborts before any read or delete",
               out == [out[0]] and out[0][0] == "tag-FAILED" and gh_calls() - start == 1, results)

        # null control: the api arm on the same-size plan makes 2N gh writes
        os.environ["GH_STUB_RC"] = "0"
        os.environ["GH_STUB_SHA"] = base
        n = 4
        plan_n = [("tag", f"archive/q{i}", base) for i in range(n)] + \
                 [("delete", f"q{i}", base) for i in range(n)]
        start = gh_calls()
        out = apply_plan("o/r", plan_n, False)
        _check("null control: the gh-api arm makes 2N writes (and N reads) for N unmoved refs",
               gh_writes(start) == 2 * n and gh_calls() - start == 3 * n
               and [v for v, _d in out] == ["tag"] * n + ["delete"] * n, results)
        os.environ.pop("GH_STUB_RC")
        os.environ.pop("GH_STUB_SHA")

        # --lossless against real objects: the content proof is a merge into main
        _check("merge_adds_nothing: a tip whose change main already holds proves",
               merge_adds_nothing("main", ok_tip, runner), results)
        _check("null control: a fixture branch with an unmerged commit does not prove",
               not merge_adds_nothing("main", plus_tip, runner), results)
        closed = {"handoff/t-ok": {"closed": [5]}, "handoff/t-plus": {"closed": [6]}}
        pl = plan({"main": g("rev-parse", "main"), "handoff/t-ok": ok_tip,
                   "handoff/t-plus": plus_tip}, closed, main_reach,
                  archive_scope="all", keep_residue=False, verdicts_drained=False,
                  lossless=True, on_main=lambda sha: merge_adds_nothing("main", sha, runner), named=frozenset())
        rules = {n: r for n, _s, _f, r, _a in pl["rows"]}
        _check("lossless keeps the unmerged-commit branch and deletes the one on main",
               rules["handoff/t-plus"] == KEEP_UNPROVEN
               and rules["handoff/t-ok"] == DELETE_CONTENT_ON_MAIN
               and [a[1] for a in pl["actions"] if a[0] == "delete"] == ["handoff/t-ok"],
               results)
        pd = plan({"handoff/t-plus": plus_tip}, closed, main_reach, archive_scope="all",
                  keep_residue=False, verdicts_drained=False, named=frozenset(), lossless=False)
        _check("null control: without --lossless the same unmerged branch is archive-deleted",
               pd["rows"][0][4] == "archive-delete", results)
    finally:
        os.environ["PATH"] = saved_path
        import shutil
        shutil.rmtree(root, ignore_errors=True)


def _self_test_receipts(results: list) -> None:
    """The prepr-receipts family against a throwaway bare remote."""
    import os
    import tempfile
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tests"))
    from throwaway_git import throwaway_git_init
    root = tempfile.mkdtemp(prefix="prune_receipts_selftest.")
    origin, seat = os.path.join(root, "origin.git"), os.path.join(root, "seat")
    throwaway_git_init(origin, "-q", "--bare")
    env = throwaway_git_init(seat, "-q", "-b", "main")

    def g(*a, **extra):
        r = subprocess.run(["git", *a], cwd=seat, env=dict(env, **extra),
                           capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(r.stderr)
        return r.stdout.strip()

    def runner(argv, **kw):
        return subprocess.run(argv, cwd=seat, env=env, **kw)

    def commit(fname, text, msg):
        with open(os.path.join(seat, fname), "w") as fh:
            fh.write(text)
        g("add", fname)
        g("commit", "-q", "-m", msg)
        return g("rev-parse", "HEAD")

    g("remote", "add", "origin", origin)
    commit("base", "0\n", "base")
    g("checkout", "-q", "-b", "fix/live")
    commit("f", "live\n", "live")
    live_t = g("rev-parse", "HEAD^{tree}")
    g("checkout", "-q", "-b", "feature/pr", "main")
    commit("f", "pr\n", "pr")
    pr_t = g("rev-parse", "HEAD^{tree}")
    g("checkout", "-q", "-b", "dead", "main")
    commit("f", "dead\n", "dead")
    dead_t = g("rev-parse", "HEAD^{tree}")
    g("checkout", "-q", "main")
    g("push", "-q", "origin", "main", "fix/live", "feature/pr")
    empty = subprocess.run(["git", "mktree"], cwd=seat, env=env, input="",
                           capture_output=True, text=True).stdout.strip()
    now = time.time()

    def receipt(tree, age_h, lanes="code"):
        when = f"@{int(now - age_h * 3600)} +0000"
        r = g("commit-tree", empty, "-m", "receipt", GIT_COMMITTER_DATE=when, GIT_AUTHOR_DATE=when)
        name = f"{tree}-{lanes}-{r}" if lanes else f"{tree}-code+closures"
        g("push", "-q", "origin", f"{r}:{RECEIPT_PREFIX}{name}")
        return name

    r_live = receipt(live_t, 48)
    r_pr = receipt(pr_t, 48, "code.closures")
    r_dead = receipt(dead_t, 48)
    r_young = receipt(dead_t, 1)
    l_old = receipt(dead_t, 48, "")
    heads_now = {ln.split()[1][len("refs/heads/"):]: ln.split()[0]
                 for ln in g("ls-remote", "--heads", origin).splitlines()}
    prs = index_prs([{"headRefName": "feature/pr", "state": "OPEN", "number": 7}])

    def held():
        return {ln.split()[1][len(RECEIPT_PREFIX):]
                for ln in g("ls-remote", origin, RECEIPT_PREFIX + "*").splitlines()}

    before = held()
    dry = prune_receipts("origin", "main", heads_now, prs, now, True, git=runner)
    _check("receipts: a dry run lists the dead old and the legacy old receipt and writes nothing",
           held() == before and {d for _v, d in dry} == {RECEIPT_PREFIX + r_dead, RECEIPT_PREFIX + l_old},
           results)
    done = prune_receipts("origin", "main", heads_now, prs, now, False, chunk=1, git=runner)
    after = held()
    _check("receipts: a live-tree old receipt (fix/ head) is kept", r_live in after, results)
    _check("receipts: a live-tree old receipt (open-PR head, two lanes) is kept", r_pr in after, results)
    _check("receipts: a dead-tree old receipt is deleted", r_dead not in after, results)
    _check("receipts: a dead-tree young receipt is kept", r_young in after, results)
    _check("receipts: a legacy two-part name goes by age alone (old deleted)", l_old not in after, results)
    _check("receipts: chunk of 1 deletes both, no FAILED entry",
           len(done) == 2 and all(v == "delete" for v, _d in done), results)
    _check("receipts: a young legacy name is kept",
           classify_receipt(l_old, frozenset(), 3600.0) == KEEP, results)
    _check("receipts: the 3-part parse anchors on both 40-hex ends",
           receipt_parse(r_live) == (live_t, "code", r_live.rsplit("-", 1)[1])
           and receipt_parse(r_live + "0") is None and receipt_parse("0" + r_live) is None
           and receipt_parse(l_old) is None, results)
    live = frozenset({live_t})
    old, young = 48 * 3600.0, 3600.0
    _check("receipts null (live-tree test): the same old receipt with no live trees is deleted",
           classify_receipt(r_live, live, old) == KEEP
           and classify_receipt(r_live, frozenset(), old) == DELETE_PREPR_RECEIPT, results)
    _check("receipts null (age test): the same dead receipt is deleted old, kept young",
           classify_receipt(r_dead, live, old) == DELETE_PREPR_RECEIPT
           and classify_receipt(r_dead, live, young) == KEEP, results)
    _check("receipts: an unreadable age is kept, never old",
           classify_receipt(r_dead, live, None) == KEEP, results)
    _check("receipts: an unreadable head refuses the run, judging no receipt",
           _refused(lambda: prune_receipts("origin", "main", {"fix/x": "f" * 40}, {}, now, True,
                                           git=runner), "unreadable"), results)
    day = 24 * 3600.0
    _check("receipts: exactly 24 h old is deleted, a second under is kept",
           classify_receipt(r_dead, live, day) == DELETE_PREPR_RECEIPT
           and classify_receipt(r_dead, live, day - 1) == KEEP, results)
    # RECEIPT_WINDOW: of a head 65 commits past main, the 64 nearest trees are live, the oldest is not.
    g("checkout", "-q", "-b", "fix/long", "main")
    long_t = [(commit("f", f"{i}\n", f"long{i}"), g("rev-parse", "HEAD^{tree}"))[1] for i in range(65)]
    long_sha = g("rev-parse", "HEAD")
    g("checkout", "-q", "main")
    lt = live_receipt_trees({"fix/long": long_sha}, "main", runner)
    _check("receipts: a head's live trees are its 64 nearest commits, not a 65th",
           lt == frozenset(long_t[1:]) and long_t[0] not in lt, results)
    # a head the checkout lacks is fetched by sha; every call captures its output.
    other = os.path.join(root, "other")
    oenv = throwaway_git_init(other, "-q", "-b", "main")

    def og(*a, **extra):
        return subprocess.run(["git", *a], cwd=other, env=dict(oenv, **extra), capture_output=True, text=True,
                              check=True).stdout.strip()

    og("commit", "-q", "--allow-empty", "-m", "elsewhere")
    o_sha, o_t = og("rev-parse", "HEAD"), og("rev-parse", "HEAD^{tree}")
    og("push", "-q", origin, "HEAD:refs/heads/fix/elsewhere")
    calls: list = []

    def spy(argv, **kw):
        calls.append((argv, kw))
        return runner(argv, **kw)

    _check("receipts: a head missing locally is fetched by sha, then read",
           live_receipt_trees({"fix/elsewhere": o_sha}, "main", spy) == frozenset({o_t})
           and any(a[:2] == ["git", "fetch"] and a[-2:] == ["origin", o_sha] for a, _k in calls)
           and all(k.get("capture_output") is True for _a, k in calls), results)
    # receipt commits the checkout lacks are fetched once, so an old dead one is judged.
    far_sha = og("commit-tree", "4b825dc642cb6eb9a060e54bf8d69288fbee4904", "-m", "far",
                 GIT_COMMITTER_DATE=f"@{int(now - 48 * 3600)} +0000")
    r_far = f"{dead_t}-code-{far_sha}"
    og("push", "-q", origin, f"{far_sha}:{RECEIPT_PREFIX}{r_far}")
    calls.clear()
    far = prune_receipts("origin", "main", heads_now, prs, now, True, git=spy)
    _check("receipts: an unfetched old receipt commit is fetched, its dead tree listed",
           [d for _v, d in far] == [RECEIPT_PREFIX + r_far]
           and any(a[:2] == ["git", "fetch"] and a[-1] == far_sha for a, _k in calls)
           and all(k.get("capture_output") is True for _a, k in calls), results)
    # a refused push is reported as delete-FAILED and aborts the later chunks.
    d1, d2 = receipt(dead_t, 48), receipt(dead_t, 49)
    pushes: list = []

    def refuse(argv, **kw):
        if argv[:2] == ["git", "push"]:
            pushes.append(kw.get("capture_output"))
            return subprocess.CompletedProcess(argv, 1, "", "refused")
        return runner(argv, **kw)

    failed = prune_receipts("origin", "main", heads_now, prs, now, False, chunk=1, git=refuse)
    _check("receipts: a refused chunk is delete-FAILED and the later chunks are not tried",
           pushes == [True] and [v for v, _d in failed] == ["delete-FAILED"]
           and "refused" in failed[0][1] and {d1, d2} <= held(), results)
    _check("receipts: an unreadable remote raises, not an empty listing",
           _refused(lambda: prune_receipts("nowhere", "main", heads_now, prs, now, True, git=runner),
                    "", exc=subprocess.CalledProcessError), results)


def _refused(fn, needle: str, exc=ValueError) -> bool:
    try:
        fn()
    except exc as e:
        return needle in str(e)
    return False


def _self_test_live_prs(results: list) -> None:
    """live_prs reads REST pages: a cloud seat's proxy refuses `gh pr list`'s GraphQL."""
    rows = [{"number": 1, "state": "open", "merged_at": None, "head": {"ref": "fix/o"},
             "base": {"ref": "handoff/b"}, "body": "rides on dispatch/a"},
            {"number": 2, "state": "closed", "merged_at": "2026-12-01T00:00:00Z",
             "head": {"ref": "fix/m"}},
            {"number": 3, "state": "closed", "merged_at": None, "head": {"ref": "fix/c"}}]
    asked: list = []

    def rest(argv):
        asked.append(argv)
        if argv[:2] == ["gh", "pr"]:
            return 1, "GraphQL refused"
        return 0, "".join(json.dumps(r) + "\n" for r in rows)

    try:
        got = live_prs("o/r", 3000, run=rest)
    except Exception as e:  # noqa: BLE001  a crash is this arm's FAIL, not the run's
        got = repr(e)
    _check("live_prs: REST rows map to the gh pr list shape (OPEN, MERGED, CLOSED)",
           got == [{"number": 1, "state": "OPEN", "headRefName": "fix/o",
                    "baseRefName": "handoff/b", "body": "rides on dispatch/a"},
                   {"number": 2, "state": "MERGED", "headRefName": "fix/m",
                    "baseRefName": None, "body": ""},
                   {"number": 3, "state": "CLOSED", "headRefName": "fix/c",
                    "baseRefName": None, "body": ""}], results)
    _check("live_prs feeds named_refs: an open PR's head, REST base and body cite",
           isinstance(got, list) and named_refs(
               {"fix/o", "handoff/b", "dispatch/a", "fix/m", "fix/c"}, got, None)
           == {"fix/o", "handoff/b", "dispatch/a"}, results)
    _check("live_prs: no `gh pr` (GraphQL) call, one REST page of state=all",
           len(asked) == 1 and asked[0][:2] == ["gh", "api"]
           and asked[0][2].startswith("repos/o/r/pulls?state=all&"), results)
    try:
        live_prs("o/r", 3000, run=lambda argv: (1, "HTTP 403"))
        raised = False
    except RuntimeError:
        raised = True
    _check("live_prs: a failed read raises, never an empty list", raised, results)
    full = "".join(json.dumps(dict(rows[0], number=n)) + "\n" for n in range(100))
    pages: list = []
    try:
        live_prs("o/r", 100, run=lambda argv: (pages.append(argv), (0, full))[1])
        raised = False
    except RuntimeError:
        raised = True
    _check("live_prs: more than `limit` pull requests raises after limit/100 pages, never truncates",
           raised and len(pages) == 1, results)
    _check("null control: exactly `limit` on a short last page reads them all",
           len(live_prs("o/r", 200, run=lambda argv: (0, full if argv[2].endswith("page=1") else ""))) == 100,
           results)


def self_test() -> int:
    results: list = []
    _self_test_live_prs(results)
    # tip_ages: one missing sha leaves only itself unread (carry 1cb52cd3); the
    # fake git fails a batch holding the missing sha, as `git log --no-walk` does.
    held = {"1" * 40: 1000, "2" * 40: 2000}
    missing = "3" * 40

    def fake_git(argv, **_kw):
        asked = argv[argv.index("--format=%H %ct") + 1:]
        if any(h not in held for h in asked):
            return subprocess.CompletedProcess(argv, 128, "", "fatal: bad object")
        return subprocess.CompletedProcess(
            argv, 0, "".join(f"{h} {held[h]}\n" for h in asked), "")

    _check("tip_ages: a batch with one missing sha still reads the others",
           tip_ages([*held, missing], 5000.0, git=fake_git) == {"1" * 40: 4000.0, "2" * 40: 3000.0},
           results)
    _check("tip_ages: the missing sha is left out, never 0",
           missing not in tip_ages([*held, missing], 5000.0, git=fake_git), results)
    _check("null control: a batch with every sha present reads the same ages",
           tip_ages(list(held), 5000.0, git=fake_git) == {"1" * 40: 4000.0, "2" * 40: 3000.0},
           results)
    calls: list = []

    def counting_git(argv, **kw):
        calls.append(argv)
        return fake_git(argv, **kw)

    _check("tip_ages: a lone missing sha costs one git call, never a re-read of itself",
           tip_ages([missing], 5000.0, git=counting_git) == {} and len(calls) == 1, results)
    calls.clear()
    _check("null control: a failed two-sha batch is re-read per sha (1 + 2 calls)",
           tip_ages(["1" * 40, missing], 5000.0, git=counting_git) == {"1" * 40: 4000.0}
           and len(calls) == 3, results)
    main_sha = "m" * 40
    merged_sha = "a" * 40          # reachable from main
    orphan_sha = "b" * 40          # parentless, not reachable from main
    reachable = {main_sha, merged_sha}

    def prs(**kw):
        return kw

    # rule: main is always kept
    _check("main keeps", classify("main", main_sha, {}, reachable) == KEEP, results)
    # rule: a tip merged into main is deleted
    _check("merged into main deletes",
           classify("fix/x", merged_sha, {}, reachable) == DELETE_MERGED, results)
    # rule 3: an open pull request is kept
    p = {"fix/x": {"open": [9], "merged": [], "closed": []}}
    _check("open PR keeps", classify("fix/x", orphan_sha, p, reachable) == KEEP,
           results)
    # null control: an open PR on an OTHERWISE-merged ref is still kept
    p = {"fix/x": {"open": [9], "merged": [4], "closed": []}}
    _check("open PR keeps even when merged (null control)",
           classify("fix/x", merged_sha, p, reachable) == KEEP, results)
    # rule 2: an unmerged handoff ref whose PR merged is deleted
    p = {"handoff/x": {"open": [], "merged": [7], "closed": []}}
    _check("handoff whose PR merged deletes",
           classify("handoff/x", orphan_sha, p, reachable) == DELETE_HANDOFF_PR,
           results)
    # ...but a handoff ref whose PR merged AND whose tip is in main takes the
    # merged-into-main rule (same action, earlier rule -- order is asserted)
    _check("merged beats handoff-pr-merged",
           classify("handoff/x", merged_sha, p, reachable) == DELETE_MERGED,
           results)
    # residue: no pull request at all
    _check("no PR is residue",
           classify("verdict/1", orphan_sha, {}, reachable) == RESIDUE_NONE,
           results)
    # residue: a closed-unmerged pull request
    p = {"fix/y": {"open": [], "merged": [], "closed": [3]}}
    _check("closed-unmerged PR is residue",
           classify("fix/y", orphan_sha, p, reachable) == RESIDUE_CLOSED, results)
    # a handoff ref that is NOT merged and whose PR is open stays (rule 3 over 2)
    p = {"handoff/z": {"open": [5], "merged": [], "closed": []}}
    _check("open handoff ref keeps",
           classify("handoff/z", orphan_sha, p, reachable) == KEEP, results)

    # rule 2 via the roster: a handoff ref that is a DONE group's branch is
    # deleted even with no same-named pull request
    _check("handoff ref that is a done group's branch deletes",
           classify("handoff/r9-ux-money", orphan_sha, {}, reachable,
                    frozenset({"handoff/r9-ux-money"})) == DELETE_HANDOFF_PR,
           results)
    _check("...but an OPEN handoff group branch still keeps",
           classify("handoff/r9-ux-money", orphan_sha,
                    {"handoff/r9-ux-money": {"open": [2], "merged": [],
                                             "closed": []}}, reachable,
                    frozenset({"handoff/r9-ux-money"})) == KEEP, results)

    # archive tag naming
    _check("archive tag is the branch under archive/",
           archive_tag("handoff/audit-r9-fixplan") ==
           "archive/handoff/audit-r9-fixplan", results)
    _check("archive tag of a two-segment ref",
           archive_tag("verdict/2132") == "archive/verdict/2132", results)
    _check("family is the first segment",
           family_of("handoff-body/abc") == "handoff-body", results)

    # the planner: every tag precedes every delete
    refs = {"main": main_sha, "fix/x": merged_sha, "handoff/x": orphan_sha}
    prs = {"handoff/x": {"open": [], "merged": [7], "closed": []}}
    plan_all = plan(refs, prs, reachable, archive_scope="all",
                    keep_residue=False, verdicts_drained=True, named=frozenset(), lossless=False)
    verbs = [a[0] for a in plan_all["actions"]]
    _check("planner tags before deletes",
           verbs == sorted(verbs, key=lambda v: 0 if v == "tag" else 1)
           and "tag" in verbs and "delete" in verbs, results)
    _check("planner never acts on main",
           all(a[1] != "main" for a in plan_all["actions"]), results)

    # --archive-scope orphans skips a tag for a main-reachable tip
    plan_orphans = plan(refs, prs, reachable, archive_scope="orphans",
                        keep_residue=False, verdicts_drained=True, named=frozenset(), lossless=False)
    tagged = {a[1] for a in plan_orphans["actions"] if a[0] == "tag"}
    _check("orphans scope tags only unmerged tips",
           archive_tag("handoff/x") in tagged and
           archive_tag("fix/x") not in tagged, results)
    _check("orphans scope still deletes the already-merged tip",
           "fix/x" in {a[1] for a in plan_orphans["actions"]
                       if a[0] == "delete"}, results)

    # --archive-scope none deletes nothing (the unarchived tip is un-undoable)
    plan_none = plan(refs, prs, reachable, archive_scope="none",
                     keep_residue=False, verdicts_drained=True, named=frozenset(), lossless=False)
    _check("archive-scope none deletes nothing",
           not any(a[0] == "delete" for a in plan_none["actions"]), results)

    # --keep-residue keeps the residue
    refs2 = dict(refs, **{"verdict/1": orphan_sha})
    plan_keep = plan(refs2, prs, reachable, archive_scope="all",
                     keep_residue=True, verdicts_drained=True, named=frozenset(), lossless=False)
    _check("keep-residue keeps a no-PR ref",
           "verdict/1" not in {a[1] for a in plan_keep["actions"]}, results)

    # the ci-probe/ family: deletable unless an open PR has it as head
    _check("a ci-probe ref with no PR deletes",
           classify("ci-probe/a", orphan_sha, {}, reachable) == DELETE_CI_PROBE, results)
    _check("a ci-probe ref with a closed PR deletes",
           classify("ci-probe/a", orphan_sha, {"ci-probe/a": {"open": [], "merged": [], "closed": [4]}},
                    reachable) == DELETE_CI_PROBE, results)
    _check("null: a ci-probe ref that is an open PR's head keeps",
           classify("ci-probe/a", orphan_sha, {"ci-probe/a": {"open": [4], "merged": [], "closed": []}},
                    reachable) == KEEP, results)
    _check("null: a probe/ ref (cloud_relay's) is not the ci-probe family",
           classify("probe/a", orphan_sha, {}, reachable) == RESIDUE_NONE, results)
    plan_probe = plan({"ci-probe/a": orphan_sha, "ci-probe/b": orphan_sha}, {"ci-probe/b": {"open": [4]}},
                      reachable, archive_scope="all", keep_residue=True, verdicts_drained=False, named=frozenset(), lossless=False)
    _check("the planner deletes the closed probe ref untagged and keeps the open one, even with --keep-residue",
           plan_probe["actions"] == [("delete", "ci-probe/a", orphan_sha)], results)

    # refusal arm: a verdict ref not drained
    raised = False
    try:
        plan({"verdict/1": orphan_sha}, {}, reachable, archive_scope="all",
             keep_residue=False, verdicts_drained=False, named=frozenset(), lossless=False)
    except ValueError:
        raised = True
    _check("refuses an undrained verdict ref", raised, results)

    # refusal arm: main scheduled for anything is impossible -- a classifier
    # that changed would still be caught by the planner's guard.
    saved = globals()["classify"]
    globals()["classify"] = lambda *a, **k: DELETE_MERGED
    raised = False
    try:
        plan({"main": main_sha}, {}, reachable, archive_scope="all",
             keep_residue=False, verdicts_drained=True, named=frozenset(), lossless=False)
    except ValueError:
        raised = True
    finally:
        globals()["classify"] = saved
    _check("refuses a plan that would act on main", raised, results)

    # refusal arm (#2310): an archive tag naming a host path refuses the plan
    leaky = "wip-sync/Users-" + "exampleuser-x"
    raised = ""
    try:
        plan({leaky: orphan_sha}, {}, reachable, archive_scope="all",
             keep_residue=False, verdicts_drained=True, named=frozenset(), lossless=False)
    except ValueError as e:
        raised = str(e)
    _check("refuses an archive tag naming a host path, without echoing it",
           "#2310" in raised and leaky not in raised, results)
    _check("and plans the same tip under a clean name (the null control)",
           plan({"wip-sync/ext-x-0123abcd": orphan_sha}, {}, reachable, archive_scope="all",
                keep_residue=False, verdicts_drained=True, named=frozenset(), lossless=False)["tags"] == 1, results)

    _self_test_keeps(results)
    _self_test_lossless(results)
    _self_test_cli(results)
    _self_test_derived(results)
    _self_test_git(results)
    _self_test_receipts(results)

    passed = sum(1 for _t, ok in results if ok)
    for tag, ok in results:
        print(f"  {'PASS' if ok else 'FAIL'}  {tag}")
    print(f"SELF-TEST {'PASS' if passed == len(results) else 'FAIL'} "
          f"({passed} checks)")
    return 0 if passed == len(results) else 1


def main(argv: list) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default="tvofi/heatpump_optimizer")
    ap.add_argument("--remote", default="origin")
    ap.add_argument("--main", default="origin/main")
    ap.add_argument("--refs-file", default="")
    ap.add_argument("--prs-file", default="")
    ap.add_argument("--roster-file", default="",
                    help="the round-9 roster JSON, so rule 2 sees a done "
                         "group's branch as a merged pull request")
    ap.add_argument("--via", choices=("push", "api"), default="push",
                    help="write by batched `git push` (no API call) or one "
                         "REST write per tag and per delete")
    ap.add_argument("--topic", default="",
                    help="restrict to one topic's refs; refused whole when "
                         "its content is not on main or it has an open PR")
    ap.add_argument("--prs-limit", type=int, default=10000,
                    help="refused, never truncated, past this many")
    ap.add_argument("--archive-scope", choices=("all", "orphans", "none"),
                    default="all")
    ap.add_argument("--keep-residue", action="store_true")
    ap.add_argument("--verdicts-drained", action="store_true")
    ap.add_argument("--prepr-receipts", action="store_true",
                    help="only the refs/prepr-receipts/* family: delete the dead-tree "
                         "receipts over 24 h old (no archive tag)")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true")
    mode.add_argument("--dry-run", action="store_true",
                      help="print the plan and write nothing (also the default)")
    ap.add_argument("--lossless", action="store_true",
                    help="delete only a ref proved lossless: tip in main, or a "
                         "merged/closed PR whose merge into main adds nothing; "
                         "requires --roster-file")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()

    refs = (read_refs_file(args.refs_file) if args.refs_file
            else live_refs(args.remote))
    prs_list = (read_prs_file(args.prs_file) if args.prs_file
                else live_prs(args.repo, args.prs_limit))
    if args.prepr_receipts:
        try:
            done = prune_receipts(args.remote, args.main, refs, index_prs(prs_list),
                                  time.time(), not args.apply)
        except ValueError as e:
            print(f"REFUSED: {e}", file=sys.stderr)
            return 2
        for verb, detail in done:
            print(f"  {verb:14} {detail}")
        return 1 if any(v.endswith("FAILED") for v, _d in done) else 0
    main_reachable = refs_reachable_from_main(args.main)
    done_branches = (done_group_branches(args.roster_file)
                     if args.roster_file else frozenset())
    open_groups = (open_group_ids(args.roster_file)
                   if args.roster_file else frozenset())
    if args.lossless and not args.roster_file:
        print("REFUSED: --lossless needs --roster-file: a live group's branch "
              "is kept only when the roster is read", file=sys.stderr)
        return 2
    roster = None
    if args.roster_file:
        import roster_lib
        roster = roster_lib.load_roster_file(args.roster_file)
    named = named_refs(refs, prs_list, roster)
    ages = (None if args.refs_file
            else tip_ages(refs.values(), time.time()))
    try:
        if args.topic:
            p = plan_topic(refs, index_prs(prs_list), args.topic, args.main,
                           main_reachable, named=named)
        else:
            p = plan(refs, index_prs(prs_list), main_reachable,
                     archive_scope=args.archive_scope,
                     keep_residue=args.keep_residue,
                     verdicts_drained=args.verdicts_drained,
                     done_branches=done_branches, open_groups=open_groups,
                     ages=ages, named=named, lossless=args.lossless,
                     on_main=lambda sha: merge_adds_nothing(args.main, sha))
    except ValueError as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps({
            "rows": [{"ref": n, "sha": s, "family": f, "rule": r,
                      "action": a} for n, s, f, r, a in p["rows"]],
            "tags": p["tags"], "deletes": p["deletes"],
            "families": family_summary(p["rows"]),
            "actions": [{"verb": v, "arg": a, "sha": s}
                        for v, a, s in p["actions"]]}, indent=1))
    else:
        for n, s, f, r, a in p["rows"]:
            print(f"{a:14} {r:26} {f:12} {n}@{s[:12]}")
        print()
        for line in family_summary(p["rows"]):
            print(line)
        print(f"\n{len(refs)} ref(s); {p['tags']} tag(s); "
              f"{p['deletes']} deletion(s)")
        print("the citation sweep (brief_lint) is a PREREQUISITE of these "
              "deletions; a brief citing a deleted ref breaks the linter")

    try:
        if args.via == "push":
            done = apply_plan_push(args.remote, p["actions"],
                                   dry_run=not args.apply,
                                   untagged=p["untagged"])
        else:
            done = apply_plan(args.repo, p["actions"], dry_run=not args.apply)
    except ApplyRefused as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        return 2
    if not args.json:
        for verb, detail in done:
            print(f"  {verb:14} {detail}")
    return 1 if any(v.endswith("FAILED") for v, _d in done) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
