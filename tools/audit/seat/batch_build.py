#!/usr/bin/env python3
"""Plans, builds and checks a batch: reviewed heads joined into one branch.

    batch_build.py plan  [--base REF] [--roster-ref REF | --roster FILE] [--member SHA[=NAME]]...
                         [--track auto|A|B] [--allow-mixed] [--max-prod-files N] [--max-prod-loc N] [--json OUT]
    batch_build.py build --plan FILE
    batch_build.py check (--plan FILE | --base REF --member SHA[=NAME]...) [--head REF] [--main REF] [--join ITEM]...
                         [--body FILE] [--whole FILE] [--box-plan OUT] [--skip-mutation-gate]
    batch_build.py --self-test

`plan` reads the roster and the verdict refs, takes every head whose newest verdict is a merge and that is neither
in the base nor in another batch, tries the merges in memory (`git merge-tree`, this repository's merge drivers) and
prints the largest set that joins without a conflict, then what each head left out collides with or waits for.
`--member` names the heads instead: the caller has chosen, so an open `after` edge is a note and not an exclusion.
`build` makes one merge commit per member in the checkout. It stops at the first conflict, prints a packet and
resolves nothing; the seat commits its resolution and runs the same command again. What is done is read from
ancestry, so there is no state file. `check` reads the joined head back. A merge is compared with the same merge
done by machine, so an edit made inside a merge commit is listed like a repair commit is. `--join` names the item
the joined head was reviewed as: only its verdict clears a commit that stands on a member.

Exit: 0 done; 1 refused, each reason on a REFUSE line; 2 unreadable or misused; 3 `build` stopped at a conflict.
"""
from __future__ import annotations

import argparse
import ast
import concurrent.futures
import itertools
import json
import re
import subprocess
import sys
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / "tests"), str(ROOT / "tools" / "ci")]

from prelude import LIGHT_LANES, NEVER_LIGHT, PRODUCTION_FILES, PRODUCTION_PREFIXES  # noqa: E402
import proof_watch  # noqa: E402  the one reader of the verdict grammar
import review_packet  # noqa: E402  which file of a verdict commit holds the text
import roster_lib  # noqa: E402  stages, `after` edges, pull request to group
import topic_grammar  # noqa: E402  `<topic>-pN`

SHA = re.compile(r"[0-9a-f]{40}")
#: verdict/<pr>, probe/rev-<pr>-<nonce> and probe/pre-<item>-<sha8>[-local<n>]: where a verdict's text is published.
VERDICT_REF = re.compile(r"refs/heads/(?:verdict/(?P<pr>\d+)|probe/rev-(?P<rev>\d+)-[0-9a-f]+"
                         r"|probe/pre-(?P<item>.+?)-[0-9a-f]{8}(?:-local\d*|-r\d+)?)")
BATCH_REF = re.compile(r"refs/heads/(?!.*-(?:comms|body)$)(?:batch/|(?:handoff|handoff-wip|fix)/.*batch).*")
EVIDENCE_HEAD = ("ev/HEAD.txt", "evidence/HEAD.txt")
WORKERS = 4
HUNK_LINES, FILE_HUNKS, SHOWN = 40, 6, 12
MARKER = re.compile(r"^(<{7}|>{7})( |$)", re.M)
COVERAGE_PATHS = LIGHT_LANES["coverage"][1]
CLAIM_FILES = frozenset({"tests/golden/claimed_drift.txt", "tests/golden/card_claimed_drift.txt"})
DEFAULT_MAX_PROD_FILES = 45
DEFAULT_MAX_PROD_LOC = 3500
CLOSING_KW = re.compile(
    r"\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s*:?\s*"
    r"(?:https?://[^\s]*/issues/|[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+#|[Gg][Hh]-|#)(\d+)\b",
    re.I,
)

#: The lines of a whole box test, for the script that runs a plan of commands in a cloud box; `--whole` holds them
#: against that script's own REQUIRED. $PINNED is main's commit there.
WHOLE = (
    "fold_ledger check :: python3 -I tools/audit/fold_ledger.py check",
    "@wave",
    "node tools/policy/policy_lint.mjs",
    "node tools/policy/brief_lint.mjs",
    "python3 tests/closure.py no-copies",
    "python3 tests/env_drift.py --claims-only $PINNED",
    "python3 tests/structure.py",
    "python3 tests/class_ratchet.py",
    "run.sh :: GATE_SCOPE=auto GATE_SCOPE_BASE=$PINNED GOLDEN_REF=$PINNED GOLDEN_MODE=drift ./tests/run.sh",
    "@coverage",
    "mutation :: python3 tests/mutation_table.py --base $PINNED --max 0",
    "@selftests",
    "python3 tests/finite_boundary.py",
)
#: What went red when round 12's batches were joined, each with the check that owns the rule.
JOIN_CHECKS = (
    ("structure rows the merge driver added up, a method without a seam", "python3 tests/structure.py"),
    ("an audit seat over its text cap", "python3 tools/audit/check_scopes.py --repo ."),
    ("ledger rows whose line another member rewrote", "python3 tests/mutation_table.py --base <base> --max 0"),
    ("a frozen script's line count, a new module no closure lists, two names that now collide",
     "PYTHONPATH=tests/hastub python3 tests/entities.py"),
)


class Unavailable(Exception):
    """A fact could not be read; never taken for an answer."""


@dataclass
class Verdict:
    ref: str
    commit: str
    item: str
    word: str
    sha: str
    line: str
    when: int
    fault: str = ""


@dataclass
class Member:
    name: str
    sha: str
    verdict_ref: str = ""
    verdict_commit: str = ""
    verdict: str = ""
    group: str = ""
    body: str = ""
    inside: str = ""
    notes: list = field(default_factory=list)


# --- git -------------------------------------------------------------------------------------------------------------

def run(repo, *args: str, ok=(0,), stdin: str | None = None) -> subprocess.CompletedProcess:
    r = subprocess.run(["git", *args], cwd=repo, input=stdin or "", capture_output=True, text=True, errors="replace")
    if r.returncode not in ok:
        raise Unavailable(f"git {' '.join(args[:4])}: rc {r.returncode}: {r.stderr.strip()[:300]}")
    return r


def out(repo, *args: str) -> str:
    return run(repo, *args).stdout.strip()


def commit_of(repo, rev: str) -> str:
    return out(repo, "rev-parse", "--verify", f"{rev}^{{commit}}")


def contains(repo, whole: str, part: str) -> bool:
    return run(repo, "merge-base", "--is-ancestor", part, whole, ok=(0, 1)).returncode == 0


def history(repo, head: str, *without: str) -> set[str]:
    """Every commit of the head that none of the others holds: one walk where many are asked for."""
    return set(out(repo, "rev-list", head, *(f"^{w}" for w in without)).split())


def missing(repo, shas) -> list[str]:
    asked = sorted(set(shas))
    got = run(repo, "cat-file", "--batch-check", stdin="".join(f"{s}\n" for s in asked)).stdout.splitlines()
    return [s for s, line in zip(asked, got) if line.endswith(" missing")]


def fetch_missing(repo, shas) -> set[str]:
    """Fetch the objects this clone lacks; returns those the remote does not give either.

    One object the remote refuses fails the whole request, so a failed request is halved down to it."""
    lack = missing(repo, shas)
    todo = [lack] if lack else []
    while todo:
        ask = todo.pop()
        if run(repo, "fetch", "-q", "--no-write-fetch-head", "origin", *ask, ok=(0, 1, 128)).returncode and len(ask) > 1:
            half = len(ask) // 2
            todo += [ask[:half], ask[half:]]
    return set(missing(repo, lack)) if lack else set()


def blobs(repo, names: list[str]) -> dict[str, str]:
    """`<commit>:<path>` -> text, for those that exist, in one git process."""
    r = subprocess.run(["git", "cat-file", "--batch"], cwd=repo, input="".join(f"{n}\n" for n in names).encode(),
                       capture_output=True)
    if r.returncode:
        raise Unavailable(f"git cat-file --batch: {r.stderr.decode(errors='replace')[:300]}")
    found, at = {}, 0
    for n in names:
        end = r.stdout.index(b"\n", at)
        head = r.stdout[at:end].decode(errors="replace")
        at = end + 1
        if not head.endswith(" missing"):
            size = int(head.rsplit(" ", 1)[1])
            found[n] = r.stdout[at:at + size].decode(errors="replace")
            at += size + 1
    return found


def need_drivers(repo) -> None:
    """A clone without the drivers reports conflicts the seats never met."""
    attrs = Path(repo, ".gitattributes")
    named = set(re.findall(r"\bmerge=(\w+)", re.sub(r"(?m)^\s*#.*", "", attrs.read_text()))) if attrs.exists() else set()
    lack = [n for n in sorted(named) if not run(repo, "config", "--get", f"merge.{n}.driver", ok=(0, 1)).stdout.strip()]
    if lack:
        raise Unavailable(f"merge driver not installed: {', '.join(lack)}; run python3 tools/merge/ledger_merge.py "
                          "--install and python3 tests/env_drift.py --install-merge-driver")


def try_merge(repo, ours: str, theirs: str) -> tuple[str, list[str]]:
    """(tree, files in conflict) of the merge in memory, the drivers applied."""
    r = run(repo, "merge-tree", "--write-tree", "--name-only", "--no-messages", "-z", ours, theirs, ok=(0, 1))
    tree, *files = r.stdout.split("\0")
    return tree, sorted({f for f in files if f}) if r.returncode else []


def joined(repo, ours: str, theirs: str, tree: str) -> str:
    """An unreferenced commit of a merge that was tried, for the next one to stand on."""
    return out(repo, "-c", "user.name=batch_build", "-c", "user.email=batch_build@localhost",
               "commit-tree", tree, "-p", ours, "-p", theirs, "-m", "batch_build trial")


def touched(repo, base: str, head: str) -> set[str]:
    names = run(repo, "diff", "--no-renames", "--name-only", "-z", f"{base}...{head}").stdout
    return {f for f in names.split("\0") if f}


def is_prod_file(path: str) -> bool:
    return path in PRODUCTION_FILES or path.startswith(PRODUCTION_PREFIXES)


def is_track_b_file(path: str) -> bool:
    return is_prod_file(path) or path.startswith(NEVER_LIGHT) or path.startswith(COVERAGE_PATHS)


def track_of(files: set[str]) -> str:
    return "B" if any(is_track_b_file(f) for f in files) else "A"


def prod_metrics(repo, base: str, head: str) -> tuple[set[str], int]:
    """(distinct production files touched, changed production LOC) in base...head."""
    rows = run(repo, "diff", "--no-renames", "--numstat", f"{base}...{head}").stdout.splitlines()
    pfiles: set[str] = set()
    loc = 0
    for row in rows:
        parts = row.split("\t", 2)
        if len(parts) != 3 or not is_prod_file(parts[2]):
            continue
        pfiles.add(parts[2])
        if parts[0].isdigit() and parts[1].isdigit():
            loc += int(parts[0]) + int(parts[1])
    return pfiles, loc


def parse_codeowners(raw: str) -> list[tuple[str, list[str]]]:
    rules: list[tuple[str, list[str]]] = []
    for line in (raw or "").splitlines():
        parts = line.split("#", 1)[0].split()
        if parts:
            rules.append((parts[0], parts[1:]))
    return rules


def codeowners_rules(repo, base: str) -> list[tuple[str, list[str]]]:
    raw = blobs(repo, [f"{base}:.github/CODEOWNERS"]).get(f"{base}:.github/CODEOWNERS")
    if raw is None:
        p = Path(repo, ".github/CODEOWNERS")
        raw = p.read_text() if p.is_file() else ""
    return parse_codeowners(raw)


def codeowner_hit(pat: str, path: str) -> bool:
    anchored = pat.startswith("/")
    p = pat.strip("/")
    if p in ("", "*", "**"):
        return True
    if pat.endswith("/") or not any(ch in p for ch in "*?["):
        if anchored or "/" in p:
            return path == p or path.startswith(p + "/")
        parts = path.split("/")
        return any(seg == p for seg in (parts[:-1] if pat.endswith("/") else parts))
    rx = re.escape(p).replace(r"\*\*", ".*").replace(r"\*", "[^/]*").replace(r"\?", "[^/]")
    if anchored or "/" in p:
        return re.fullmatch(rx + ("(?:/.*)?" if pat.endswith("/") else ""), path) is not None
    return re.search(rf"(?:^|/){rx}(?:$|/)", path) is not None


def is_codeowned(path: str, rules: list[tuple[str, list[str]]]) -> bool:
    owners: list[str] = []
    for pat, who in rules:
        if codeowner_hit(pat, path):
            owners = who
    return bool(owners)


def serial_reason(repo, base: str, head: str, files: set[str],
                  co_rules: list[tuple[str, list[str]]]) -> str:
    """Why a head is Track S (mandatory serial), or empty string if batchable."""
    bfiles = [f for f in sorted(files) if f.endswith("_budgets.json")]
    if bfiles:
        fork = out(repo, "merge-base", base, head)
        text = blobs(repo, [f"{r}:{f}" for f in bfiles for r in (fork, head)])
        for f in bfiles:
            try:
                old_n = numbers(json.loads(text.get(f"{fork}:{f}", "{}")))
                new_n = numbers(json.loads(text.get(f"{head}:{f}", "{}")))
            except ValueError:
                return f"unreadable budget file {f}"
            for key in sorted(old_n.keys() & new_n.keys()):
                if new_n[key] > old_n[key]:
                    return f"raises budget cap in {f} ({key}: {old_n[key]} -> {new_n[key]})"
    for f in sorted(files):
        if f in CLAIM_FILES or (f.startswith("tests/golden/") and f.endswith("claimed_drift.txt")):
            return f"modifies claim file {f}"
    for f in sorted(files):
        if is_codeowned(f, co_rules):
            return f"touches code-owned path {f}"
    return ""


def closing_issues(text: str) -> set[int]:
    return {int(m.group(1)) for m in CLOSING_KW.finditer(text or "")}


def member_closing_issues(repo, m: Member, roster: dict | None, listing: str) -> set[int]:
    """Union of a constituent member's closing issues from roster and handoff-body/*."""
    owed: set[int] = set()
    if roster:
        byid = {g.get("group"): g for g in roster.get("groups", [])}
        g = byid.get(m.group) if m.group else group_of(roster, m.name, m.sha)
        if g:
            for n in (g.get("fixes") or g.get("issues") or []):
                if isinstance(n, int) and not isinstance(n, bool):
                    owed.add(n)
                elif isinstance(n, str) and n.isdigit():
                    owed.add(int(n))
    refs = {ref.removeprefix("refs/heads/"): sha for ref, sha in refs_of(listing)}
    bsha = ""
    if m.body and m.body.startswith("handoff-body/"):
        bname = m.body.split(" ", 1)[0]
        bsha = refs.get(bname, "")
    if not bsha:
        bname = f"handoff-body/{m.name}"
        bsha = refs.get(bname, "")
    if bsha:
        fetch_missing(repo, [bsha])
        found = blobs(repo, [f"{bsha}:BODY.md", f"{bsha}:body.md"])
        btext = found.get(f"{bsha}:BODY.md") or found.get(f"{bsha}:body.md") or ""
        owed |= closing_issues(btext)
    return owed


# --- verdicts --------------------------------------------------------------------------------------------------------

def refs_of(listing: str) -> list[tuple[str, str]]:
    return [(f[1], f[0]) for f in (line.split() for line in listing.splitlines()) if len(f) == 2 and SHA.fullmatch(f[0])]


def read_verdicts(repo, listing: str) -> tuple[list[Verdict], list[str]]:
    """Every published verdict inside the grammar, and the refs that could not be read."""
    refs = [(ref, sha, m) for ref, sha in refs_of(listing) if (m := VERDICT_REF.fullmatch(ref))]
    gone = fetch_missing(repo, [sha for _, sha, _ in refs])
    unread = [ref for ref, sha, _ in refs if sha in gone]
    refs = [r for r in refs if r[1] not in gone]
    texts = blobs(repo, [f"{sha}:{p}" for _, sha, _ in refs for p in ("VERDICT.md", "verdict.md", *EVIDENCE_HEAD)])
    times = dict(line.split() for line in run(
        repo, "log", "--no-walk", "--stdin", "--format=%H %ct",
        stdin="".join(f"{sha}\n" for _, sha, _ in refs)).stdout.splitlines())
    found = []
    for ref, sha, m in refs:
        text = review_packet.verdict_text(sha, lambda c, p: texts.get(f"{c}:{p}", ""))
        line = text.split("\n")[0].rstrip()
        got = proof_watch.parse_verdict(line)
        if got is None:
            unread.append(ref)
            continue
        heads = [h for p in EVIDENCE_HEAD for h in SHA.findall(texts.get(f"{sha}:{p}", ""))]
        fault = f"its evidence names {heads[0][:12]}" if heads and got[1] not in heads else ""
        item = m["pr"] or m["rev"] or re.sub(r"-r\d+$", "", m["item"])
        found.append(Verdict(ref, sha, item, got[0], got[1], line, int(times[sha]), fault))
    return found, unread


def ruling(verdicts: list[Verdict], sha: str) -> tuple[Verdict | None, str]:
    """The merge verdict that holds for this very head, or why there is none."""
    mine = [v for v in verdicts if v.sha == sha]
    if not mine:
        return None, "no verdict names this head"
    last = max(mine, key=lambda v: (v.when, v.word == "blocked"))
    if last.word != "merge":
        return None, f"{last.ref} blocks it"
    return (None, f"{last.ref}: {last.fault}") if last.fault else (last, "")


# --- which heads -----------------------------------------------------------------------------------------------------

def group_of(roster: dict, item: str, sha: str) -> dict | None:
    """The roster group a reviewed head belongs to: by its recorded head, its pull request, its item name."""
    groups = roster.get("groups", [])
    byid = {g.get("group"): g for g in groups}
    for g in groups:
        if (g.get("resume") or {}).get("commit") == sha:
            return g
    if item.isdigit():
        return byid.get(roster_lib.group_for_pr(roster, item))
    want = roster_lib.norm_group(topic_grammar.base(item))
    hits = [g for g in groups if f"-{want}-" in f"-{roster_lib.norm_group(str(g.get('group')))}-"]
    exact = [g for g in hits if roster_lib.norm_group(str(g.get("group"))).endswith("-" + want)]
    hits = exact or hits
    return hits[0] if len(hits) == 1 else None


def body_ref(group: dict | None, item: str, listing: str) -> str:
    """The published body of a member: its pull request, else the handoff-body ref of its own name, the last round
    first, else that of its group's branch. A part never takes another part's body."""
    if item.isdigit():
        return f"#{item}"
    refs = {ref.removeprefix("refs/heads/"): sha for ref, sha in refs_of(listing)}
    own = [(int(m[1] or 1), n) for n in refs
           if (m := re.fullmatch(rf"handoff-body/(?:.+-)?{re.escape(item)}(?:-r(\d+))?", n))]
    branch = ((group or {}).get("resume") or {}).get("branch") or ""
    name = max(own)[1] if own else "handoff-body/" + branch.rsplit("/", 1)[-1]
    if not own and topic_grammar.PART.fullmatch(item):
        return ""
    return f"{name} at {refs[name][:12]}" if name in refs else ""


def own_branch(ref: str, item: str) -> bool:
    return re.fullmatch(rf"(?:.+-)?{re.escape(item)}(?:-r\d+)?", ref.rsplit("/", 1)[-1]) is not None


def successor(repo, group: dict | None, held: Verdict, verdicts: list[Verdict]) -> tuple[str, str]:
    """(why the head the group's roster row records replaces this reviewed one, a note where that is open)."""
    resume = (group or {}).get("resume") or {}
    now, branch = resume.get("commit") or "", resume.get("branch") or ""
    if not SHA.fullmatch(now) or now == held.sha:
        return "", ""
    if topic_grammar.PART.fullmatch(held.item) and not own_branch(branch, held.item):
        return "", ""  # the row records one part; this is another
    said = f"the roster records {now[:12]} for {group['group']}"
    if missing(repo, [now]):
        return "", f"{said}, which could not be read"
    if contains(repo, now, held.sha):
        return f"superseded by {now[:12]}, the head the roster records for {group['group']}", ""
    if later := next((v for v in verdicts if v.sha == now and v.when > held.when), None):
        return f"{said}, judged later by {later.ref.removeprefix('refs/heads/')}", ""
    return "", "" if contains(repo, held.sha, now) else said


def discover(repo, base: str, roster: dict, verdicts: list[Verdict], listing: str,
             batch_refs: list[str]) -> tuple[list[Member], list[tuple[str, str]]]:
    """(candidates, left out with the reason): one head per reviewed item, its newest verdict deciding."""
    refs = refs_of(listing)
    batches = [(r, s) for r, s in refs if (r in batch_refs if batch_refs else BATCH_REF.fullmatch(r))]
    recorded = [c for g in roster.get("groups", []) if SHA.fullmatch(c := (g.get("resume") or {}).get("commit") or "")]
    gone = fetch_missing(repo, [s for _, s in batches] + [v.sha for v in verdicts if v.word == "merge"] + recorded)
    old, holds = history(repo, base), {r: history(repo, s, base) for r, s in batches if s not in gone}
    left = [(f"batch {r}", "its head could not be read, so what it holds is unknown") for r, s in batches if s in gone]
    newest: dict[str, Verdict] = {}
    for v in sorted(verdicts, key=lambda v: (v.when, v.word == "blocked")):
        newest[v.item] = v

    def is_batch(ref: str, v: Verdict) -> bool:
        """An item's own branch may say "batch" in its name; it is one when it brings another item's reviewed head."""
        return ref in batch_refs or not own_branch(ref, v.item) or any(
            w.word == "merge" and w.item != v.item and w.sha in holds[ref] and not contains(repo, v.sha, w.sha)
            for w in verdicts)

    found, taken = [], set()
    for v in newest.values():
        if v.word != "merge" or v.sha in taken:
            continue
        held, why = ruling(verdicts, v.sha)
        where = f"{v.item} {v.sha[:12]}"
        if v.sha in gone:
            left.append((where, "the head could not be read"))
        elif v.sha in old:
            continue
        elif held is None:
            left.append((where, why))
        elif (home := next((r for r, has in holds.items() if v.sha in has and is_batch(r, v)), None)):
            left.append((where, f"in batch {home.removeprefix('refs/heads/')}"))
        else:
            g = group_of(roster, v.item, v.sha)
            stage = ((g or {}).get("resume") or {}).get("stage")
            if g and not roster_lib.is_open(g):
                left.append((where, f"{g['group']} is {stage}"))
                continue
            replaced, note = successor(repo, g, held, verdicts)
            if replaced:
                left.append((where, replaced))
                continue
            taken.add(v.sha)
            found.append(Member(v.item, v.sha, held.ref, held.commit, held.line, (g or {}).get("group", ""),
                                body_ref(g, v.item, listing), notes=[n for n in ("" if g else "no roster group found", note) if n]))
    rank = {g.get("group"): i for i, g in enumerate(roster.get("groups", []))}
    return sorted(found, key=lambda m: (rank.get(m.group, len(rank)), m.name)), left


def named(repo, base: str, wanted: list[str], verdicts: list[Verdict], roster: dict,
          listing: str) -> tuple[list[Member], list[str]]:
    """(members, refusals) for `--member SHA[=NAME]`."""
    found, refused = [], []
    for w in wanted:
        rev, _, name = w.partition("=")
        fetch_missing(repo, [rev])
        sha = commit_of(repo, rev)
        held, why = ruling(verdicts, sha)
        if held is None:
            refused.append(f"{name or rev} {sha[:12]}: {why}")
            continue
        g = group_of(roster, held.item, sha)
        found.append(Member(name or held.item, sha, held.ref, held.commit, held.line, (g or {}).get("group", ""),
                            body_ref(g, held.item, listing)))
        if contains(repo, base, sha):
            found[-1].notes.append("already in the base")
    return found, refused


# --- the largest set -------------------------------------------------------------------------------------------------

def edges(repo, base: str, members: list[Member], roster: dict) -> tuple[dict, dict]:
    """({head: heads it waits for}, {head: open groups no candidate answers}) from the roster's `after`."""
    byid = {g.get("group"): g for g in roster.get("groups", [])}
    heads: dict[str, list[Member]] = {}
    for m in members:
        heads.setdefault(m.group, []).append(m)
    needs: dict = {m.sha: set() for m in members}
    waits: dict = {m.sha: [] for m in members}
    for m in members:
        for a in (byid.get(m.group) or {}).get("after") or []:
            g = byid.get(a)
            if g is None or not roster_lib.is_open(g) or not roster_lib.gates(g):
                continue
            head = (g.get("resume") or {}).get("commit") or ""
            if head and not missing(repo, [head]) and (contains(repo, base, head) or contains(repo, m.sha, head)):
                continue
            mates = {p.sha for p in heads.get(a, []) if p.sha == head}
            if mates:
                needs[m.sha] |= mates
            else:
                waits[m.sha].append(f"{a} ({(g.get('resume') or {}).get('stage')})")
    return needs, waits


def ordered(members: list[Member], before: dict) -> list[Member]:
    """The members with everything in `before[sha]` earlier; otherwise the order given."""
    left, done, res = list(members), set(), []
    all_ = {m.sha for m in members}
    while left:
        m = next((m for m in left if before[m.sha] & all_ <= done), None)
        if m is None:
            raise Unavailable("the `after` edges form a circle: " + ", ".join(m.name for m in left))
        left.remove(m)
        done.add(m.sha)
        res.append(m)
    return res


def largest(order: list[str], forbidden, needs: dict, inside: dict) -> list[str]:
    """The choice from `order` that brings in the most heads, completes no forbidden set and meets every need; of equal
    ones the first in the order. `inside[x]`: the candidates whose heads come with x."""
    best: list[str] = []
    most = 0
    rest = [frozenset().union(order[i:], *(inside[m] for m in order[i:])) for i in range(len(order) + 1)]

    def go(i: int, chosen: list[str], have: frozenset) -> None:
        nonlocal best, most
        if len(have | rest[i]) <= most:
            return
        if i == len(order):
            best, most = chosen, len(have)
            return
        m = order[i]
        now = have | {m} | inside[m]
        # A head that holds a colliding one has resolved that collision itself: only the chosen heads are held together.
        if needs[m] <= now and not any(m in f and f <= {*chosen, m} for f in forbidden):
            go(i + 1, [*chosen, m], now)
        go(i + 1, chosen, have)

    go(0, [], frozenset())
    return best


def propose(repo, base: str, members: list[Member], needs: dict,
            keep: bool) -> tuple[list[Member], list[tuple[Member, str]]]:
    """(the batch in merge order, [(member left out, why)]).

    Heads are tried on the base, then in pairs where they touch a common file. The largest set free of those
    collisions is then merged in full; a conflict only three heads make together becomes one more forbidden set and
    the choice is made again, so the set printed has been joined as a whole. `keep` leaves nobody out: each collision
    is then a note on the member, for a build that a seat resolves."""
    by = {m.sha: m for m in members}
    held = {a: history(repo, a) for a in by}
    inside = {a: frozenset(b for b in by if b != a and b in held[a]) for a in by}
    order = [m.sha for m in ordered(members, {s: needs[s] | inside[s] for s in by})]
    files = {s: touched(repo, base, s) for s in order}
    clash: dict[frozenset, list[str]] = {}
    with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
        alone = dict(zip(order, pool.map(lambda s: try_merge(repo, base, s), order)))
        clash |= {frozenset([s]): c for s, (_, c) in alone.items() if c}
        trial = {s: joined(repo, base, s, t) for s, (t, c) in alone.items() if not c}
        pairs = [(a, b) for a, b in itertools.combinations(order, 2) if a in trial and b in trial
                 and a not in inside[b] and b not in inside[a] and files[a] & files[b]]
        for (a, b), (_, c) in zip(pairs, pool.map(lambda p: try_merge(repo, trial[p[0]], p[1]), pairs)):
            if c:
                clash[frozenset([a, b])] = c
    while True:
        chosen = largest(order, clash, needs, inside)
        at, bad = base, None
        for i, s in enumerate(chosen):
            tree, c = try_merge(repo, at, s)
            if c:
                share = frozenset(p for p in chosen[:i] if files[p] & set(c)) or frozenset(chosen[:i])
                bad = (share | {s}, c)
                break
            at = joined(repo, at, s, tree)
        if bad is None:
            break
        clash[bad[0]] = bad[1]
    for s in order:
        if s not in chosen and (host := next((c for c in chosen if s in inside[c]), None)):
            by[s].inside = by[host].name
    have = {s for s in order if s in chosen or by[s].inside}
    left = []
    for s in order:
        if s in have:
            continue
        why = [f"collides with {', '.join(by[o].name for o in order if o in f and o != s) or 'the base'}: {' '.join(c)}"
               for f, c in clash.items() if s in f and f - {s} <= have]
        why += [f"waits for {by[n].name}" for n in needs[s] - have]
        left.append((by[s], "; ".join(why) or "not in the largest set"))
    if keep:
        for m, why in left:
            m.notes.append(why)
        return [by[s] for s in order], []
    return [by[s] for s in order if s in have], left


# --- build -----------------------------------------------------------------------------------------------------------

def message(m: Member, batch: str) -> str:
    grp = f"Group: {m.group}\n" if m.group else ""
    return (f"Merge {m.name} at {m.sha[:12]} into {batch}\n\nMember: {m.sha}\n{grp}{m.verdict}\n"
            f"Its verdict: {m.verdict_ref.removeprefix('refs/heads/')} at {m.verdict_commit[:12]}\n")


def hunks(text: str) -> list[list[str]]:
    res, cur = [], None
    for line in text.splitlines():
        if line.startswith("<<<<<<<"):
            cur = []
        if cur is not None:
            cur.append(line)
            if line.startswith(">>>>>>>"):
                res.append(cur)
                cur = None
    return res


def packet(repo, base: str, m: Member, done: list[Member], files: list[str]) -> str:
    """What the seat needs to resolve one stopped merge: both sides' hunks, both sides' verdicts."""
    lines = [f"CONFLICT {m.name} {m.sha}", f"  incoming: {m.verdict} ({m.verdict_ref})"]
    for f in files:
        ours = [d for d in done if f in touched(repo, base, d.sha)]
        lines.append(f"FILE {f}")
        lines += [f"  here: {d.name}: {d.verdict} ({d.verdict_ref})" for d in ours] or ["  here: the base"]
        path = Path(repo, f)
        found = hunks(path.read_text(errors="replace")) if path.is_file() else []
        if not found:
            stages = {line.split()[2] for line in out(repo, "ls-files", "-u", "--", f).splitlines()}
            lines.append("  no text hunk: " + ("deleted here" if "2" not in stages else
                                               "deleted by the incoming head" if "3" not in stages else "binary or mode"))
        for h in found[:FILE_HUNKS]:
            lines += [f"  | {x}" for x in h[:HUNK_LINES]]
            lines += [f"  and {len(h) - HUNK_LINES} more lines"] if len(h) > HUNK_LINES else []
        lines += [f"  and {len(found) - FILE_HUNKS} more hunks"] if len(found) > FILE_HUNKS else []
    return "\n".join(lines)


def build(repo, plan: dict, verdicts: list[Verdict]) -> int:
    members = [Member(**m) for m in plan["members"]]
    refused = [f"{m.name} {m.sha[:12]}: {why}" for m in members for held, why in [ruling(verdicts, m.sha)] if not held]
    if refused:
        print("\n".join(f"REFUSE {r}" for r in refused))
        return 1
    need_drivers(repo)
    if Path(repo, out(repo, "rev-parse", "--git-path", "MERGE_HEAD")).exists():
        raise Unavailable("a merge is open here: commit its resolution, then run this again")
    if out(repo, "status", "--porcelain", "--untracked-files=no"):
        raise Unavailable("the checkout has uncommitted changes")
    if not contains(repo, "HEAD", plan["base"]):
        raise Unavailable(f"HEAD does not hold the plan's base {plan['base'][:12]}")
    done: list[Member] = []
    for m in members:
        if contains(repo, "HEAD", m.sha):
            print(f"HAVE  {m.name} {m.sha[:12]}")
        else:
            r = run(repo, "merge", "--no-ff", "-m", message(m, plan["batch"]), m.sha, ok=(0, 1))
            if r.returncode:
                files = run(repo, "diff", "--no-renames", "--name-only", "--diff-filter=U", "-z").stdout.split("\0")
                files = [f for f in files if f]
                if not files:
                    raise Unavailable(f"git merge {m.name}: {(r.stderr or r.stdout).strip()[:300]}")
                print(packet(repo, plan["base"], m, done, files))
                print(f"STOPPED at {m.name}: resolve, `git add`, `git commit --no-edit`, then run the same build again")
                return 3
            print(f"MERGE {m.name} {m.sha[:12]} -> {out(repo, 'rev-parse', 'HEAD')[:12]}")
        done.append(m)
    print(f"BUILT {plan['batch']} {out(repo, 'rev-parse', 'HEAD')} members={len(done)}")
    return 0


# --- check -----------------------------------------------------------------------------------------------------------

def own_commits(repo, base: str, head: str, members: list[Member], main: str) -> list[dict]:
    """The batch's own commits, oldest first: reachable from the head and from no member, the base or main. Each
    with the files a person wrote in it; a merge the machine makes byte for byte has none.

    A member that was cut from the batch itself holds the batch's merges, and its verdict judged only its own
    change. So of a member that holds other members, the commits standing on those are listed too, `under` it."""
    hosts = [m for m in members if any(o.sha != m.sha and contains(repo, m.sha, o.sha) for o in members)]
    plain = [f"^{m.sha}" for m in members if m not in hosts]
    walk = ("rev-list", "--topo-order", "--reverse", "--parents")
    rows = out(repo, *walk, head, f"^{base}", f"^{main}", *plain).splitlines()
    rest = set(out(repo, "rev-list", head, f"^{base}", f"^{main}", *(f"^{m.sha}" for m in members)).splitlines())
    under = {}
    for h in hosts:
        for o in members:
            if o.sha != h.sha and contains(repo, h.sha, o.sha):
                for sha in out(repo, "rev-list", "--ancestry-path", f"{o.sha}..{h.sha}").split():
                    under.setdefault(sha, h.name)

    def read(row: str) -> dict:
        sha, *parents = row.split()
        c = {"sha": sha, "parents": parents, "subject": out(repo, "log", "-1", "--format=%s", sha), "conflicts": [],
             "under": "" if sha in rest else under[sha]}
        if len(parents) == 2:
            tree, c["conflicts"] = try_merge(repo, *parents)
            diff = run(repo, "diff-tree", "-r", "--no-renames", "--name-only", "-z", tree, f"{sha}^{{tree}}").stdout
        else:
            diff = run(repo, "diff-tree", "-r", "--root", "--no-commit-id", "--no-renames", "--name-only", "-z", sha).stdout
        c["files"] = sorted({f for f in diff.split("\0") if f})
        c["beyond"] = [f for f in c["files"] if f not in c["conflicts"]] if len(parents) == 2 else []
        return c

    with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
        return list(pool.map(read, [r for r in rows if r.split()[0] in rest or r.split()[0] in under]))


def merged_by(repo, commits: list[dict], m: Member) -> str:
    """The batch's merge that brought the member in; "" where the base's side did."""
    return next((c["sha"] for c in commits if any(contains(repo, p, m.sha) for p in c["parents"][1:])
                 and not contains(repo, c["parents"][0], m.sha)), "")


def some(files: list[str]) -> str:
    return " ".join(files[:SHOWN]) + (f" and {len(files) - SHOWN} more" if len(files) > SHOWN else "")


def numbers(value, at: str = "") -> dict[str, float]:
    if isinstance(value, dict):
        return {k: v for key, sub in value.items() for k, v in numbers(sub, f"{at}.{key}" if at else str(key)).items()}
    return {at: value} if isinstance(value, (int, float)) and not isinstance(value, bool) else {}


def budget_rows(repo, base: str, head: str, members: list[Member]) -> list[str]:
    """Every budget row the join moves; one that several members moved was computed by a merge, never measured."""
    files = [f for f in sorted(touched(repo, base, head)) if f.endswith("_budgets.json")]
    revs = {"base": base, "head": head} | {m.name: m.sha for m in members}
    forks = {m.name: out(repo, "merge-base", base, m.sha) for m in members}
    text = blobs(repo, [f"{r}:{f}" for f in files for r in {*revs.values(), *forks.values()}])
    res = []
    for f in files:
        at = {r: numbers(json.loads(text.get(f"{r}:{f}", "{}"))) for r in {*revs.values(), *forks.values()}}
        for key in sorted(at[base].keys() | at[head].keys()):
            old, new = at[base].get(key), at[head].get(key)
            by = [m.name for m in members if at[m.sha].get(key) != at[forks[m.name]].get(key)]
            if old != new or len(by) > 1:
                up = " RAISED" if None not in (old, new) and new > old else ""
                summed = f" moved by {len(by)} members, measure it again" if len(by) > 1 else ""
                res.append(f"{f} {key}: {old} -> {new}{up}{summed}")
    return res


def member_table(repo, members: list[Member], commits: list[dict]) -> str:
    rows = ["| item | group | reviewed sha | merged by | its body | its verdict |", "|---|---|---|---|---|---|"]
    for m in members:
        by = merged_by(repo, commits, m)
        rows.append(f"| {m.name} | {m.group or '-'} | `{m.sha}` | {f'`{by[:12]}`' if by else 'the base'} | "
                    f"{m.body or 'not found'} | `{m.verdict_ref.removeprefix('refs/heads/')}` at `{m.verdict_commit[:12]}` |")
    return "\n".join(rows)


def required_missing(whole: str, lines) -> list[str]:
    """The steps the box script's own REQUIRED owes and `lines` lack. Read as data; the script is not run."""
    for node in ast.parse(whole).body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "REQUIRED" for t in node.targets):
            owed = ast.literal_eval(node.value)
            return [k for k, rx in owed.items() if not any(re.search(rx, line.split(" :: ")[-1]) for line in lines)]
    raise Unavailable("--whole: no REQUIRED table in that file")


def jobs(repo, base: str) -> tuple[list[str], list[str]]:
    """(report lines, the box plan) for the checkout, which stands on the batch's head."""
    r = subprocess.run([sys.executable, "tests/closure.py", "select", "--diff", base, "--json"], cwd=repo,
                       capture_output=True, text=True)
    try:
        got = json.loads(r.stdout[r.stdout.index("{"):])
    except ValueError as e:
        raise Unavailable(f"tests/closure.py select: {r.stderr.strip()[-300:]}") from e
    report = [f"SCRIPTS mode={got['mode']} {len(got['run'])} scripts" + (f": {got['reason']}" if got["reason"] else "")]
    with tempfile.NamedTemporaryFile("w", suffix=".txt") as f:
        f.write("".join(f"{x}\n" for x in got["changed"]))
        f.flush()
        r = subprocess.run([sys.executable, "-I", "tools/ci/shards.py", "plan", "--ref", "HEAD", "--changed", f.name],
                           cwd=repo, capture_output=True, text=True)
    shards = next((x.partition("=")[2] for x in r.stdout.splitlines() if x.startswith("fast_plan=")), "")
    if not shards:
        raise Unavailable(f"tools/ci/shards.py plan: {r.stderr.strip()[-300:] or 'no plan'}")
    split = json.loads(shards)
    for k in range(1, split["n"] + 1):
        mine = [s for s, box in split["s"].items() if box == k and s in got["run"]]
        report.append(f"BOX suite {k}/{split['n']}: {' '.join(mine) or 'nothing selected'}")
    floor = json.loads(Path(repo, "hacs.json").read_text())["homeassistant"]
    return report, [*WHOLE, f"ha-start :: tools/audit/seat/nightly_ha_local.sh {floor}"]


def readers(repo, base: str, head: str, main: str, members: list[Member], commits: list[dict],
            verdicts: list[Verdict], join) -> tuple[dict, dict, list[str]]:
    """({commit: the verdict that judged it}, {commit: {item: verdict that holds it and does not say so}}, the `join`
    items without a verdict here), over the batch's own commits.

    A verdict judges its item's change. So it covers what lies under its head, but not a commit that stands on any
    of a member's commits or on another item's reviewed head: that one is the join, and a lane cut from the batch
    holds it unread. History cannot tell such a lane from the joined head, so the caller names the join's own item."""
    inside = {c["sha"] for c in commits} - {m.sha for m in members}
    reviewed = sorted((v for v in verdicts if v.sha in inside and v.word == "merge" and not v.fault
                       and ruling(verdicts, v.sha)[0]), key=lambda v: v.when)
    below = {v.sha: history(repo, v.sha, base, main) for v in reviewed}
    above = {s: set(out(repo, "rev-list", "--ancestry-path", f"{s}..{head}").split()) for s in below}
    items: dict[str, set] = {}
    for v in reviewed:
        items.setdefault(v.sha, set()).add(v.item)
    on_member = set().union(*(history(repo, m.sha, base, main) for m in members))
    by, over = {}, {}
    for row in commits:  # oldest first, so a parent is settled before what stands on it
        c, joins = row["sha"], not on_member.isdisjoint(row["parents"])
        if joins:
            on_member.add(c)
        holds = [v for v in reviewed if c in below[v.sha]]

        def judges(v: Verdict) -> bool:
            return v.item in join or not joins and all(v.item in items[s] for s in below if c in above[s])

        by[c] = next((v for v in holds if judges(v)), None)
        over[c] = {v.item: v for v in holds}
    return by, over, [i for i in join if i not in {v.item for v in reviewed}]


def check(repo, base: str, head: str, main: str, members: list[Member], verdicts: list[Verdict], *,
          join=(), body: str | None = None, whole: str | None = None, box_plan: str | None = None,
          roster: dict | None = None, listing: str = "", skip_mutation_gate: bool = False) -> int:
    need_drivers(repo)
    if head != base and contains(repo, main, head):
        raise Unavailable(f"{main[:12]} holds the head, so none of its commits would be read: give --main {base[:12]}")
    refused = []
    for m in members:
        held, why = ruling(verdicts, m.sha)
        if held is None:
            refused.append(f"{m.name} {m.sha[:12]}: {why}")
        else:
            m.verdict_ref, m.verdict_commit, m.verdict = held.ref, held.commit, held.line
        if not contains(repo, head, m.sha):
            refused.append(f"{m.name} {m.sha[:12]}: not in the head")
    commits = own_commits(repo, base, head, members, main)
    print(f"HEAD {head} base {base[:12]} members={len(members)} own commits={len(commits)}")
    judged_by, unlisted, unknown = readers(repo, base, head, main, members, commits, verdicts, join)
    refused += [f"--join {item}: no merge verdict of that item is on a commit of this head" for item in unknown]
    withheld: dict[str, Verdict] = {}
    for c in commits:
        if not c["files"]:
            if len(c["parents"]) == 2:
                print(f"MECHANICAL {c['sha'][:12]} {c['subject']}")
                continue
        left = [f for f in c["files"] if (t := blobs(repo, [f"{c['sha']}:{f}"]).get(f"{c['sha']}:{f}")) and MARKER.search(t)
                and not any(MARKER.search(blobs(repo, [f"{p}:{f}"]).get(f"{p}:{f}", "")) for p in c["parents"])]
        if left:
            refused.append(f"{c['sha'][:12]}: conflict markers committed in {' '.join(left)}")
        by, over = judged_by[c["sha"]], unlisted[c["sha"]]
        if not by:
            withheld |= over
        state = (f"REVIEWED by {by.ref.removeprefix('refs/heads/')}" if by else
                 f"NEEDS-REVIEW unless {c['under']}'s verdict judged it" if c["under"] else
                 f"NEEDS-REVIEW unless {' or '.join(over)}'s verdict judged the join" if over else "NEEDS-REVIEW")
        what = "repair" if len(c["parents"]) < 2 else "resolved by hand" if c["conflicts"] else "edited in a clean merge"
        extra = f"; outside the conflict: {some(c['beyond'])}" if c["conflicts"] and c["beyond"] else ""
        print(f"{state} {c['sha'][:12]} {what}: {some(c['files'])}{extra} | {c['subject']}")
    for item, v in withheld.items():
        print(f"UNLISTED {item} {v.sha[:12]} {v.ref.removeprefix('refs/heads/')}: a head missing from the member list, "
              f"or the verdict on the join; if it is that, --join {item}")
    for line in budget_rows(repo, base, head, members):
        print(f"BUDGET {line}")
    ledger = out(repo, "diff", "--no-renames", "--name-status", base, head, "--", "tests/mutation_ledger").splitlines()
    print("LEDGER " + " ".join(f"{word}={sum(x.startswith(k) for x in ledger)}"
                               for k, word in (("A", "added"), ("M", "changed"), ("D", "deleted"))))
    for why, cmd in JOIN_CHECKS:
        print(f"JOIN-CHECK {cmd.replace('<base>', base[:12])}  # {why}")
    if out(repo, "rev-parse", "HEAD") != head or out(repo, "status", "--porcelain"):
        print("SCRIPTS unread: the checkout is not clean on the head, and the selection reads the checkout")
    else:
        report, plan = jobs(repo, base)
        print("\n".join(report))
        print("\n".join(f"JOB {i} {line}" for i, line in enumerate(plan, 1)))
        if whole is None:
            print("JOBS not held against the box script's REQUIRED: no --whole")
        elif lack := required_missing(whole, plan):
            refused.append(f"the box plan lacks {', '.join(lack)}")
        if box_plan:
            Path(box_plan).write_text("".join(f"{line}\n" for line in plan))
    head_track = track_of(touched(repo, base, head))
    if head_track == "B":
        if skip_mutation_gate:
            print("MUTATION skipped (--skip-mutation-gate)")
        elif out(repo, "rev-parse", "HEAD") != head or out(repo, "status", "--porcelain"):
            refused.append("mutation gate unread: checkout is not clean on the head")
        elif not Path(repo, "tests/mutation_table.py").is_file():
            refused.append("mutation gate unavailable: tests/mutation_table.py missing")
        else:
            mr = subprocess.run(
                [sys.executable, "tests/mutation_table.py", "--scope", "changed", "--base", base, "--max", "0"],
                cwd=repo, capture_output=True, text=True, errors="replace",
            )
            combined_mut = f"{mr.stdout}\n{mr.stderr}"
            if mr.returncode == 0 and "INCONCLUSIVE" not in combined_mut.upper():
                print("MUTATION ok: 0 unpinned changed sites")
            else:
                tail_line = (combined_mut.strip().splitlines() or [f"rc {mr.returncode}"])[-1][:160]
                kind = "inconclusive" if mr.returncode == 0 else "failed"
                refused.append(f"mutation gate {kind} (tests/mutation_table.py --scope changed "
                               f"--base {base[:12]} --max 0: {tail_line})")
    print(member_table(repo, members, commits))
    if body is not None:
        refused += [f"the body does not name {m.name}'s {what}" for m in members
                    for what, text in (("head", m.sha), ("verdict", m.verdict_ref.removeprefix("refs/heads/")))
                    if text and text not in body]
        refused += [f"the body omits roster group {m.group} for {m.name}" for m in members
                    if m.group and not re.search(rf"(?<![A-Za-z0-9_-]){re.escape(m.group)}(?![A-Za-z0-9_-])", body)]
        body_closed = closing_issues(body)
        for m in members:
            for n in sorted(member_closing_issues(repo, m, roster, listing) - body_closed):
                refused.append(f"the body omits closing reference for {m.name}'s issue #{n}")
    print("\n".join(f"REFUSE {r}" for r in refused) or "CHECK ok: every member is in the head with its merge verdict")
    return 1 if refused else 0


# --- command line ----------------------------------------------------------------------------------------------------

def read_roster(repo, a) -> tuple[dict, str, str]:
    """(the roster, where it was read, its path), the place printed: an old round's answers like a current one."""
    if a.roster:
        roster, where, path = roster_lib.load_roster_file(a.roster), a.roster, ""
    else:
        ref = roster_lib.reader_ref(str(repo), a.roster_ref)
        path = roster_lib.roster_path(str(repo), ref)
        roster, where = roster_lib.show_roster(str(repo), ref, path), f"{ref}:{path}"
    print(f"ROSTER {where}")
    return roster, where, path


def later_round(path: str, listing: str) -> str:
    """The roster branch on origin of a round after the one `path` names; "" when there is none."""
    refs, n, found = {r for r, _ in refs_of(listing)}, roster_lib.roster_round(path), ""
    while f"refs/heads/{(branch := roster_lib.round_branch(path.replace(f'wave-r{n}-', f'wave-r{n + 1}-')))}" in refs:
        found, n, path = branch, n + 1, path.replace(f"wave-r{n}-", f"wave-r{n + 1}-")
    return found


def plan_cmd(repo, a, listing: str, verdicts: list[Verdict]) -> int:
    need_drivers(repo)
    base, (roster, where, path) = commit_of(repo, a.base), read_roster(repo, a)
    chosen = a.roster or a.roster_ref
    if not chosen and (newer := later_round(path, listing)):
        print(f"REFUSE {where} is an older round's roster: fetch {newer}, then give --roster-ref origin/{newer}")
        return 1
    left: list[tuple[str, str]] = []
    if a.member:
        members, refused = named(repo, base, a.member, verdicts, roster, listing)
        if refused:
            print("\n".join(f"REFUSE {r}" for r in refused))
            return 1
    else:
        members, left = discover(repo, base, roster, verdicts, listing, a.batch_ref)
    if members and not any(m.group for m in members):
        said = f"no candidate has a group in {where}, so no `after` edge was read"
        if not chosen:
            print(f"REFUSE {said}: name the round's roster with --roster-ref")
            return 1
        print(f"NOTE {said}")
    files_by = {m.sha: touched(repo, base, m.sha) for m in members}
    co_rules = codeowners_rules(repo, base)
    serial_out: list[tuple[Member, str]] = []
    batchable: list[Member] = []
    for m in members:
        why_s = serial_reason(repo, base, m.sha, files_by[m.sha], co_rules)
        if why_s:
            serial_out.append((m, why_s))
        else:
            batchable.append(m)
    members = batchable
    tracks = {m.sha: track_of(files_by[m.sha]) for m in members}
    a_ms = [m for m in members if tracks[m.sha] == "A"]
    b_ms = [m for m in members if tracks[m.sha] == "B"]
    want_track = getattr(a, "track", "auto")
    allow_mixed = getattr(a, "allow_mixed", False)
    if want_track == "A":
        for m in b_ms:
            left.append((f"{m.name} {m.sha[:12]}", "track B (excluded by --track A)"))
        members, plan_track = a_ms, "A"
    elif want_track == "B":
        for m in a_ms:
            left.append((f"{m.name} {m.sha[:12]}", "track A (excluded by --track B)"))
        members, plan_track = b_ms, "B"
    else:
        if a_ms and b_ms and not allow_mixed:
            for m, why_s in serial_out:
                print(f"SERIAL {m.sha} {why_s}")
            print(f"REFUSE cross-track mix: Track A ({', '.join(m.name for m in a_ms)}) and "
                  f"Track B ({', '.join(m.name for m in b_ms)}); pass --track A|B or --allow-mixed")
            return 1
        plan_track = "mixed" if (a_ms and b_ms) else ("B" if b_ms else "A")
    needs, waits = edges(repo, base, members, roster)
    if a.member:
        for m in members:
            m.notes += [f"open `after`: {', '.join(waits[m.sha])}"] if waits[m.sha] else []
    else:
        # A head that waits for an open group takes what waits for it along.
        while stuck := [m for m in members if waits[m.sha] or needs[m.sha] - {x.sha for x in members}]:
            for m in stuck:
                left.append((f"{m.name} {m.sha[:12]}", "waits for " + (", ".join(waits[m.sha]) or "a head left out")))
            members = [m for m in members if m not in stuck]
    batch, out_ = propose(repo, base, members, needs, a.keep_colliding)
    max_files = getattr(a, "max_prod_files", DEFAULT_MAX_PROD_FILES)
    max_loc = getattr(a, "max_prod_loc", DEFAULT_MAX_PROD_LOC)
    if plan_track in ("B", "mixed") and batch:
        capped, cap_out, seen_files, seen_loc, kept_shas = [], [], set(), 0, set()
        for m in batch:
            if m.inside and m.inside in {x.name for x in capped}:
                capped.append(m)
                kept_shas.add(m.sha)
                continue
            if needs.get(m.sha, set()) - kept_shas:
                cap_out.append((m, "waits for a head deferred by Track B size cap"))
                continue
            pfiles, ploc = prod_metrics(repo, base, m.sha)
            next_files = seen_files | pfiles
            next_loc = seen_loc + ploc
            if (max_files >= 0 and len(next_files) > max_files) or (max_loc >= 0 and next_loc > max_loc):
                cap_out.append((m, f"exceeds Track B cap (prod files {len(next_files)}/{max_files}, "
                                   f"prod LOC {next_loc}/{max_loc})"))
                continue
            seen_files, seen_loc = next_files, next_loc
            capped.append(m)
            kept_shas.add(m.sha)
        batch = capped
        out_ = [*out_, *cap_out]
    print(f"BASE {base}")
    print(f"TRACK {plan_track}")
    for m, why_s in serial_out:
        print(f"SERIAL {m.sha} {why_s}")
    for m in batch:
        tail = "".join(f"; {n}" for n in ([f"comes inside {m.inside}"] if m.inside else []) + m.notes)
        print(f"MEMBER {m.name} {m.sha} {m.verdict_ref.removeprefix('refs/heads/')}{tail}")
    for m, why in out_:
        print(f"LEFT {m.name} {m.sha[:12]}: {why}{''.join(f'; {n}' for n in m.notes)}")
    for where, why in left:
        print(f"LEFT {where}: {why}")
    print(f"PLAN members={len(batch)} left={len(out_) + len(left)} serial={len(serial_out)}")
    if a.json:
        Path(a.json).write_text(json.dumps({"batch": a.name, "base": base, "track": plan_track,
                                            "members": [asdict(m) for m in batch]}))
    return 0


def main(argv: list[str]) -> int:
    if argv == ["--self-test"]:
        import batch_build_selftest
        return batch_build_selftest.self_test()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    pl, bu, ch = sub.add_parser("plan"), sub.add_parser("build"), sub.add_parser("check")
    for s in (pl, bu, ch):
        s.add_argument("--repo", default=".")
        s.add_argument("--listing", help="saved `git ls-remote origin` output, instead of asking origin")
    for s in (pl, ch):
        s.add_argument("--base")
        s.add_argument("--member", action="append", default=[], metavar="SHA[=NAME]")
        s.add_argument("--roster-ref")
        s.add_argument("--roster")
    pl.add_argument("--name", default="the batch", help="the batch's name in its merge commits")
    pl.add_argument("--batch-ref", action="append", default=[], help="full ref of another batch, instead of the name rule")
    pl.add_argument("--keep-colliding", action="store_true", help="leave no named head out: `build` stops at each conflict")
    pl.add_argument("--track", choices=("auto", "A", "B"), default="auto",
                    help="partition into Track A or Track B; auto refuses cross-track mixing unless --allow-mixed")
    pl.add_argument("--allow-mixed", action="store_true", help="allow mixing Track A and Track B candidates")
    pl.add_argument("--max-prod-files", type=int, default=DEFAULT_MAX_PROD_FILES,
                    help="Track B cap on distinct production files (default 45)")
    pl.add_argument("--max-prod-loc", type=int, default=DEFAULT_MAX_PROD_LOC,
                    help="Track B cap on gross changed production LOC (added + deleted, default 3500)")
    pl.add_argument("--json")
    bu.add_argument("--plan", required=True)
    ch.add_argument("--plan")
    ch.add_argument("--head", default="HEAD")
    ch.add_argument("--main", default="origin/main")
    ch.add_argument("--join", action="append", default=[], metavar="ITEM",
                    help="the item the joined head was reviewed as, e.g. batch-b of probe/pre-batch-b-<sha8>")
    ch.add_argument("--skip-mutation-gate", action="store_true",
                    help="skip the Track B unpinned-mutant --max 0 gate (offline unit tests only)")
    for o in ("--body", "--whole", "--box-plan"):
        ch.add_argument(o)
    a = p.parse_args(argv)
    try:
        repo = Path(out(a.repo, "rev-parse", "--show-toplevel"))
        listing = Path(a.listing).read_text() if a.listing else run(repo, "ls-remote", "origin").stdout
        verdicts, unread = read_verdicts(repo, listing)
        for ref in unread:
            print(f"batch_build: no verdict read from {ref}", file=sys.stderr)
        if a.cmd == "plan":
            a.base = a.base or "origin/main"
            return plan_cmd(repo, a, listing, verdicts)
        plan = json.loads(Path(a.plan).read_text()) if a.plan else None
        if a.cmd == "build":
            return build(repo, plan, verdicts)
        if plan is None and not (a.base and a.member):
            p.error("check takes --plan, or --base with --member")
        base = commit_of(repo, a.base or plan["base"])
        roster = None
        if a.roster or a.roster_ref:
            roster = read_roster(repo, a)[0]
        else:
            try:
                roster = read_roster(repo, a)[0]
            except (Unavailable, roster_lib.RosterNotFound) as exc:
                print(f"NOTE roster unread ({exc}); constituent roster issues/fixes not checked")
                roster = None
        if a.member:
            members, refused = named(repo, base, a.member, verdicts, roster or {"groups": []}, listing)
            if refused:
                print("\n".join(f"REFUSE {r}" for r in refused))
                return 1
        else:
            members = [Member(**m) for m in plan["members"]]
        text = {k: Path(v).read_text() if v else None for k, v in (("body", a.body), ("whole", a.whole))}
        return check(repo, base, commit_of(repo, a.head), commit_of(repo, a.main), members, verdicts,
                     join=a.join, box_plan=a.box_plan, roster=roster, listing=listing,
                     skip_mutation_gate=a.skip_mutation_gate, **text)
    except (Unavailable, roster_lib.RosterNotFound, OSError) as e:
        print(f"batch_build: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
