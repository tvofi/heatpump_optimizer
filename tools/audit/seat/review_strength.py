#!/usr/bin/env python3
"""Review strength from the verdict bus: real-catch blocks per reviewed PR.

    python3 tools/audit/seat/review_strength.py --self-test
    python3 tools/audit/seat/review_strength.py [--fetch] \\
        --window E=2026-10-15T12:37Z..2026-10-19T14:50Z \\
        --window L=2026-10-19T14:50Z..2026-10-21T14:50Z \\
        [--by kind|class|clause|prior-merge|origin|size|product|fixer[+...] ...] \\
        [--roster REF:PATH] [--as-of T] [--guardrail]

R10-FLOW-YIELD-PROBE (owner ruling R13). Everything is read over git: no
REST call, so no rate limit and no 403. `--fetch` first fetches
`refs/heads/{review,verdict,probe}/*` and the tags from the remote.

THE RULE. A verdict is a commit on a `review/<pr>` ref, or on its
`archive/review/<pr>` tag once prune_refs.py has archived the ref (and a
`verdict/<pr>` copy likewise), whose subject matches
`verdict: #<pr> Fix review: merge|blocked <40hex>`. A blocked one carries
`<class>:` after the sha. A commit reachable from several review refs counts
once. A window holds the verdicts whose COMMITTER time falls in
[from, until); its reviewed PRs are the distinct PRs of those verdicts.
A blocked verdict is REAL when its class is in REAL_CATCH (the flow study's
"Guardrail baselines" list) or in `--real-extra`, otherwise BOOKKEEPING. A subject that names the
grammar's prefix but not its shape is printed on its own `outside` row,
never folded in.

THE VOCABULARY. The block classes the reviewer is taught are read from
`--tree`'s web-fix-wave.js VERDICT_CLASSES literal, never copied here; a
tree without one refuses. REAL_CATCH is the study's judgement of which words
name a catch, and is the one list this file types. The header prints it
split into the taught real words, the taught words it leaves bookkeeping
(so a newly taught class shows there until REAL_CATCH judges it) and the
untaught real words reviewers wrote. `--by route` keys a block on the class
the wave routes it to: its word when taught, else `other` (parseVerdict's
rule). Each subject names ONE class, so a verdict blocked for two
reasons counts once, under the class its reviewer wrote first.

THE CLAUSE (`--by clause`; card E11-N-ROLE-CLAUSE, decision 0018 section 3;
card E13-ROLE-CLAUSES). The wave script's VERDICT_CLAUSES object, beside the
list and read from the same `--tree` text, names for each taught class the
role-contract clause its block enforces, `<role>.md step N`, `'machinery'` for
CI/gate/seat mechanics, or null where no step does. A block counts on its
clause's row, keyed on the class word, so a window reviewed before the map
existed reads by clause with no re-review. A clause resolves when
`dev/governance/roles/<role>.md` at `--tree` holds a line opening `N. `;
`'machinery'` prints `machinery`; any other value, a section name included, is
the row `UNRESOLVED <clause>`, also printed in the header with its class. A
class mapped to null is `(no clause) <word>`, an untaught word `(untaught)
<word>`, a block naming none `(no class)`, a merge `(merge)`: each its own row,
none folded into a clause. A map whose keys are not exactly the taught classes,
or a tree with no map, refuses `--by clause` and leaves every other stratum
read. `--role-clauses` reads `ROLE_VERDICT_CLAUSES` from the same `--tree` text
and resolves each non-fix-review role's per-clause verdict class map
(`design-review.md`, `plan-review.md`, `verifier.md`).

    real per PR = real blocks / reviewed PRs  (one PR blocked in 6 rounds
                  counts 6, so a few long PRs dominate it)
    incidence   = reviewed PRs with >= 1 real block / reviewed PRs

STRATA (`--by`). Kind: `cloud` when the verdict's bus nonce prefix names a
probe return, a ref `probe/rev-<pr>-<nonce[:8]>` or tag
`archive/probe/rev-<pr>-<nonce[:8]>` (cloud_relay.sh's return path), or its
`verdict/<pr>` copy's `bus-confirmed:` id starts with `cloud` or ends in
`-cloud`; `local` otherwise. Route: above. Prior-merge: the PR already had a `merge`
verdict on the bus (a re-review a carry could replace). Class: the raw class
word, `(merge)` for a merge verdict, `(no class)` for a block naming none. Origin, fixer: from the roster file at `--roster REF:PATH`, joined on
the first `R<n>-...` group token of `dev/programme/delivery/<pr>.md` at
`--tree`. Else they are joined on the roster `resume.branch`. Origin is `finding` when the
group lists issues, findings or fixes, `group` when it lists none, `none`
with no group. Size, product: the PR's diff, `--tree`'s first-parent merge of it when
there is one, else its last verdict's head against its merge base with `--tree`.
Delivery rows are excluded, and product means it touches
`custom_components/` or `blueprints/`. `a+b` crosses two strata.

AS OF (`--as-of T`, default the latest window's until). The four fact strata
are taken as of T, so a verdict, merge or roster edit after T moves none of
them. The last verdict is the last one before T, and `--tree` and the roster
REF are each resolved to their last first-parent commit dated at or before
T (both printed). A PR with no verdict before T reads `(unreviewed at T)`
in every fact stratum. Every figure is then a function of the bus, the two refs
and T, not of a tip's position when it is run.
First-pass m/n: of the PRs whose FIRST bus verdict falls in the window, the
m whose first verdict is `merge`.

GUARDRAIL (`--guardrail`; R10-FLY-YIELD-GUARD, yield-probe.md's threshold).
REAL is widened by REAL_EXTRA, the record's nine words outside the study's
list. Each arm takes the last N PRs by first verdict before the latest
window's until (a tie broken by PR number). A seat-family arm restricts them
to the verdicts that family gave, and reads its incidence k/N against the
binomial P(X <= k | N, P0), P0 = 0.28 (24/85, the post-cloud regime). The
all arm is N = 30 and trips at k <= 4 (P = 0.0495); the cloud and local arms
are N = 20 and trip at k <= 1 (k = 2 reads P = 0.0526, above ALPHA). An arm
with fewer than N PRs is insufficient, never a trip. A trip means: audit the
last reviews with a planted defect, the one calibration that separates weak
review from a scarce supply of defects; it decides nothing (R13: report-only
until the owner adopts a threshold). The last line names every blocked word
neither real nor taught: a word to classify, never silently bookkeeping. A
model arm, `model:<m>` (N = 20), follows the kind arms for each model a
verdict/<pr> copy's `bus-model:` line names (bus.sh confirm, from the dispatch
record); a verdict without that line is kind-only, never a guessed model.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from math import comb
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch_build  # noqa: E402 -- the one owner of VERDICT_REF
import proof_watch  # noqa: E402 -- the one owner of the verdict-line grammar
import review_packet  # noqa: E402 -- which file of a verdict commit holds the text
import roster_lib  # noqa: E402 -- the one owner of the group-id shape

REAL_CATCH = frozenset({
    "harness", "class-open", "test-vacuous", "vacuous-test", "vacuous-check",
    "mutation-vacuous", "mutant-survives", "mutation-survivor",
    "mutation-untriaged", "mutation", "architecture-unsound", "metric-gamed",
    "defect", "product-tradeoff-regression", "policy-regression",
    "figures-false", "code-defect"})
#: Taught VERDICT_CLASSES words deliberately classified as bookkeeping (not real catches, #5465).
BOOKKEEPING_CLASSES = frozenset({
    "null-control", "claims", "version", "head-moved", "carry-missing",
    "root-cause-unanswered", "preflight-mismatch", "conflict", "other",
    "root-cause-detectable", "root-cause-unrecorded", "absorb-verify",
    "ci-red", "ci-wait", "ci-pending", "ci-cancelled", "red-unanswered",
    "body", "contract", "carry", "ungated", "introduced-red",
    "class-ratchet-red", "seat-refused"})
REAL_EXTRA = frozenset({
    "regression", "flaky-arm", "claim-false", "control-failed", "claim-refuted",
    "rule-dropped", "null-control-false", "red-at-head", "tests-red"})
ALPHA = 0.05
P0 = 0.28
ARMS = ((None, 30), ("cloud", 20), ("local", 20))
VERDICT_RE = re.compile(
    r"verdict: #(\d+) Fix review: (merge|blocked) ([0-9a-f]{40})(?: ([^\s:]+):)?")
PREFIX_RE = re.compile(r"verdict: #(\d+) Fix review:")
NONCE_RE = re.compile(r"^bus-nonce:\s*([0-9a-f]{32})", re.M)
PROBE_RE = re.compile(r"rev-(\d+)-([0-9a-f]{8})$")
CONFIRMED_RE = re.compile(r"^bus-confirmed:\s*(\S+) \(review/\d+ at ([0-9a-f]{40})\)", re.M)
MODEL_RE = re.compile(r"^bus-model: (\S+)$", re.M)
MODEL_N = 20
GROUP_RE = re.compile(rf"\b({roster_lib.GROUP_NAME})\b")
MERGE_RE = re.compile(r"Merge pull request #(\d+) from \S+?/(\S+)")
STRATA = ("kind", "class", "route", "clause", "prior-merge", "origin", "size", "product", "fixer")
WAVE_SCRIPT = ".claude/workflows/web-fix-wave.js"
CLASSES_RE = re.compile(r"const VERDICT_CLASSES = \[([^\]]*)\]")
WORD_RE = re.compile(r"'([a-z][a-z0-9-]*)'")
ROLES_DIR = "dev/governance/roles"
CLAUSES_RE = re.compile(r"const VERDICT_CLAUSES = [{]([^}]*)[}]")
PAIR_RE = re.compile(r"'([a-z][a-z0-9-]*)':\s*(?:'([^']*)'|null)")
CLAUSE_RE = re.compile(r"([a-z][a-z-]*\.md) step ([1-9][0-9]*)")
FACT_STRATA = {"origin", "fixer", "size", "product"}


def git(repo: Path, *a: str, check: bool = True) -> str:
    return subprocess.run(["git", "-C", str(repo), *a], capture_output=True,
                          text=True, check=check).stdout


def when(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc)


def refs(repo: Path, pattern: str) -> list[str]:
    return git(repo, "for-each-ref", "--format=%(refname)", pattern).split()


_ALIAS_CACHE: dict[str, str] | None = None


def verdict_aliases() -> dict[str, str]:
    """Read canonical VERDICT_ALIASES solely through policy_lint.mjs --verdict-aliases (no ALIASES_RE)."""
    global _ALIAS_CACHE
    if _ALIAS_CACHE is not None:
        return dict(_ALIAS_CACHE)
    proc = subprocess.run(
        ["node", str(ROOT / "tools/policy/policy_lint.mjs"), "--verdict-aliases"],
        capture_output=True, text=True,
    )
    if proc.returncode != 0:
        raise SystemExit(f"review_strength: policy_lint --verdict-aliases failed (rc {proc.returncode}): {(proc.stderr or proc.stdout).strip()[:200]}")
    try:
        data = json.loads(proc.stdout)
    except ValueError as exc:
        raise SystemExit(f"review_strength: invalid JSON from policy_lint --verdict-aliases: {exc}") from exc
    if not isinstance(data, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in data.items()):
        raise SystemExit("review_strength: policy_lint --verdict-aliases did not return a string map")
    _ALIAS_CACHE = dict(data)
    return dict(_ALIAS_CACHE)


def load(repo: Path, remote: str, real: frozenset = REAL_CATCH,
         aliases: dict[str, str] | None = None) -> tuple[list[dict], list[str]]:
    """Every verdict on the bus, oldest first, and the outside-grammar subjects."""
    alias_map = verdict_aliases() if aliases is None else aliases
    probes = set()
    for r in refs(repo, f"refs/remotes/{remote}/probe/") + refs(repo, "refs/tags/archive/probe/"):
        m = PROBE_RE.search(r)
        if m:
            probes.add((int(m[1]), m[2]))
    confirmed, models = {}, {}
    for r in refs(repo, f"refs/remotes/{remote}/verdict/") + refs(repo, "refs/tags/archive/verdict/"):
        for msg in git(repo, "log", "--format=%B%x00", r).split("\0"):
            for m in CONFIRMED_RE.finditer(msg):
                confirmed[m[2]] = m[1]
                mm = MODEL_RE.search(msg)
                if mm:
                    models[m[2]] = mm[1]
    seen, out, outside = set(), [], []
    for r in refs(repo, f"refs/remotes/{remote}/review/") + refs(repo, "refs/tags/archive/review/"):
        for line in git(repo, "log", "--format=%H%x09%cI%x09%s", r).splitlines():
            sha, t, subj = line.split("\t", 2)
            if sha in seen or not PREFIX_RE.match(subj):
                continue
            seen.add(sha)
            m = VERDICT_RE.match(subj)
            if not m:
                outside.append(subj)
                continue
            body = git(repo, "show", f"{sha}:VERDICT.md", check=False)
            n = NONCE_RE.search(body)
            nonce = n[1] if n else ""
            rid = confirmed.get(sha, "")
            cloud = (int(m[1]), nonce[:8]) in probes or rid.startswith("cloud") or rid.endswith("-cloud")
            raw_cls = m[4] or ""
            cls = alias_map.get(raw_cls, raw_cls) if m[2] == "blocked" and raw_cls else raw_cls
            out.append(dict(pr=int(m[1]), t=when(t), kind=m[2], head=m[3],
                            raw_cls=raw_cls, cls=cls,
                            real=m[2] == "blocked" and (raw_cls in real or cls in real),
                            reviewer="cloud" if cloud else "local", model=models.get(sha, "")))
    # #5343: also read verdicts published only on batch_build.VERDICT_REF homes
    # (probe/pre-*, probe/rev-*, verdict/<pr> and their archive tags).
    rem_prefix = f"refs/remotes/{remote}/"
    arc_prefix = "refs/tags/archive/"
    extra_refs = (refs(repo, f"{rem_prefix}probe/") + refs(repo, f"{arc_prefix}probe/")
                  + refs(repo, f"{rem_prefix}verdict/") + refs(repo, f"{arc_prefix}verdict/"))
    for r in extra_refs:
        if r.startswith(rem_prefix):
            tail = r[len(rem_prefix):]
        elif r.startswith(arc_prefix):
            tail = r[len(arc_prefix):]
        else:
            continue
        vm = batch_build.VERDICT_REF.fullmatch(f"refs/heads/{tail}")
        if not vm:
            continue
        item = vm["pr"] or vm["rev"] or re.sub(r"-r\d+$", "", vm["item"])
        if not item.isdigit():
            continue
        pr = int(item)
        is_probe_ref = tail.startswith("probe/")
        for line in git(repo, "log", "--format=%H%x09%cI%x09%s", r).splitlines():
            sha, t, _ = line.split("\t", 2)
            if sha in seen:
                continue
            if not is_probe_ref and CONFIRMED_RE.search(git(repo, "log", "-1", "--format=%B", sha)):
                continue
            body = review_packet.verdict_text(sha, lambda c, p: git(repo, "show", f"{c}:{p}", check=False))
            if not body:
                continue
            first = body.splitlines()[0].rstrip()
            got = proof_watch.parse_verdict_class(first)
            if not got:
                if first.startswith("Fix review:"):
                    seen.add(sha)
                    outside.append(first)
                continue
            seen.add(sha)
            kind, head, raw_cls = got
            n = NONCE_RE.search(body)
            nonce = n[1] if n else ""
            rid = confirmed.get(sha, "")
            cloud = is_probe_ref or (pr, nonce[:8]) in probes or rid.startswith("cloud") or rid.endswith("-cloud")
            cls = alias_map.get(raw_cls, raw_cls) if kind == "blocked" and raw_cls else raw_cls
            out.append(dict(pr=pr, t=when(t), kind=kind, head=head,
                            raw_cls=raw_cls, cls=cls,
                            real=kind == "blocked" and (raw_cls in real or cls in real),
                            reviewer="cloud" if cloud else "local", model=models.get(sha, "")))
    out.sort(key=lambda v: v["t"])
    merged = set()
    for v in out:
        v["prior_merge"] = v["pr"] in merged
        if v["kind"] == "merge":
            merged.add(v["pr"])
    return out, outside


def verdict_classes(text: str) -> tuple[str, ...]:
    """The block classes the wave script teaches, read from its VERDICT_CLASSES literal; refuses without one."""
    m = CLASSES_RE.search(text)
    words = tuple(WORD_RE.findall(m[1])) if m else ()
    if not words:
        raise SystemExit(f"review_strength: no VERDICT_CLASSES literal in {WAVE_SCRIPT}")
    return words


def verdict_clauses(text: str, taught: tuple[str, ...]) -> dict[str, str | None]:
    """Each taught class's contract clause (None: no step enforces it), read from the wave script's
    VERDICT_CLAUSES literal; refuses without one, or when its keys are not exactly the taught classes."""
    m = CLAUSES_RE.search(text)
    if not m:
        raise SystemExit(f"review_strength: no VERDICT_CLAUSES literal in {WAVE_SCRIPT}")
    pairs = PAIR_RE.findall(re.sub(r"//[^\n]*", "", m[1]))
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)) or set(keys) != set(taught):
        raise SystemExit(f"review_strength: VERDICT_CLAUSES keys are not the taught classes, one each: "
                         f"missing {sorted(set(taught) - set(keys))}, untaught {sorted(set(keys) - set(taught))}, "
                         f"twice {sorted({k for k in keys if keys.count(k) > 1})}")
    return {k: clause or None for k, clause in pairs}


def clause_rows(clauses: dict[str, str | None], role_text) -> dict[str, str]:
    """Each taught class's `--by clause` row. `role_text(name)` is the text of the role contract
    `name` under ROLES_DIR, empty or None when there is no such file."""
    rows = {}
    for cls, clause in clauses.items():
        if clause is None:
            rows[cls] = f"(no clause) {cls}"
            continue
        if clause == "machinery":
            rows[cls] = "machinery"
            continue
        m = CLAUSE_RE.fullmatch(clause)
        text = role_text(m[1]) if m else None
        rows[cls] = (clause if text and re.search(rf"^{m[2]}\. ", text, re.M)
                     else f"UNRESOLVED {clause}")
    return rows


def role_verdict_clauses(text: str) -> dict[str, dict[str, str | None]]:
    """Read ROLE_VERDICT_CLAUSES from the wave script text; refuses when absent or malformed."""
    m = re.search(r"(?:^|\n)const ROLE_VERDICT_CLAUSES = \{", text)
    if not m:
        raise SystemExit(f"review_strength: no ROLE_VERDICT_CLAUSES literal in {WAVE_SCRIPT}")
    start = m.end() - 1
    depth, in_str, i = 0, False, start
    while i < len(text):
        ch = text[i]
        if not in_str and ch == "/" and i + 1 < len(text) and text[i + 1] == "/":
            nl = text.find("\n", i)
            i = len(text) if nl < 0 else nl + 1
            continue
        if ch == "'" and (i == 0 or text[i - 1] != "\\"):
            in_str = not in_str
        elif not in_str:
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    break
        i += 1
    if depth != 0:
        raise SystemExit(f"review_strength: unterminated ROLE_VERDICT_CLAUSES literal in {WAVE_SCRIPT}")
    body = re.sub(r"//[^\n]*", "", text[start + 1:i])
    entries = re.findall(r"'([a-z][a-z-]*\.md)':\s*\{([^}]*)\}", body)
    roles: dict[str, dict[str, str | None]] = {}
    for role, inner in entries:
        if role in roles:
            raise SystemExit(f"review_strength: ROLE_VERDICT_CLAUSES names {role} twice")
        pairs = PAIR_RE.findall(inner)
        keys = [k for k, _ in pairs]
        if not keys or len(keys) != len(set(keys)):
            raise SystemExit(f"review_strength: ROLE_VERDICT_CLAUSES[{role!r}] is empty or has duplicate keys")
        roles[role] = {k: clause or None for k, clause in pairs}
    if not roles:
        raise SystemExit(f"review_strength: ROLE_VERDICT_CLAUSES has no role entries in {WAVE_SCRIPT}")
    return roles


def role_clause_rows(role_clauses: dict[str, dict[str, str | None]], role_text) -> dict[str, dict[str, str]]:
    """Resolve every class in ROLE_VERDICT_CLAUSES using clause_rows."""
    return {role: clause_rows(clauses, role_text) for role, clauses in role_clauses.items()}


def tree_clauses(repo: Path, tree: str, taught: tuple[str, ...]) -> dict[str, str]:
    """clause_rows for the wave script and the role contracts of `tree`."""
    role = lambda name: git(repo, "show", f"{tree}:{ROLES_DIR}/{name}", check=False)
    return clause_rows(verdict_clauses(git(repo, "show", f"{tree}:{WAVE_SCRIPT}"), taught), role)


def class_sets(taught: tuple[str, ...], real: frozenset) -> dict[str, list[str]]:
    """REAL's words split by whether the vocabulary teaches them, and the taught words REAL leaves out."""
    return {"taught real": sorted(set(taught) & real), "taught bookkeeping": sorted(set(taught) - real),
            "untaught real": sorted(real - set(taught))}


def as_of(repo: Path, ref: str, t: datetime) -> str:
    """`ref`'s last first-parent commit dated at or before `t`; refuses when it has none."""
    sha = git(repo, "rev-list", "-1", "--first-parent", f"--before={t.isoformat()}", ref).strip()
    if not sha:
        raise SystemExit(f"review_strength: {ref} has no commit at or before {t:%Y-%m-%dT%H:%MZ}")
    return sha


def pr_facts(repo: Path, tree: str, roster: str | None, verdicts: list[dict],
             until: datetime) -> dict[int, dict]:
    """origin, fixer, size and product per PR (the strata needing more than the bus), as of `until`."""
    groups = {}
    tree = as_of(repo, tree, until)
    ref = ""
    if roster:
        ref, path = roster.split(":", 1)
        ref = as_of(repo, ref, until)
        for g in json.loads(git(repo, "show", f"{ref}:{path}"))["groups"]:
            groups[g["group"]] = g
    print(f"facts as of {until:%Y-%m-%dT%H:%MZ}: tree {tree[:12]} roster {ref[:12] or '-'}")
    merges = {}
    for line in git(repo, "log", "--first-parent", "--format=%H%x09%P%x09%s", tree).splitlines():
        sha, parents, subj = line.split("\t", 2)
        m = MERGE_RE.match(subj)
        if m and len(parents.split()) == 2 and int(m[1]) not in merges:
            merges[int(m[1])] = (sha, parents.split()[1], m[2])
    last = {v["pr"]: v["head"] for v in verdicts if v["t"] < until}
    facts = {}
    for pr, head in last.items():
        row = git(repo, "show", f"{tree}:dev/programme/delivery/{pr}.md", check=False)
        grp = row_group(row, groups)
        if pr in merges:
            base, head, branch = merges[pr][0] + "^1", merges[pr][1], merges[pr][2]
        else:
            base, branch = tree, ""
        if grp is None and branch:
            grp = next((x for x in groups.values()
                        if (x.get("resume") or {}).get("branch") in (branch, branch.removesuffix("-pr"))), None)
        mb = git(repo, "merge-base", base, head, check=False).strip()
        lines, files = 0, []
        for ln in git(repo, "diff", "--numstat", mb, head, check=False).splitlines() if mb else []:
            a, d, f = ln.split("\t", 2)
            files.append(f)
            if not f.startswith("dev/programme/delivery/"):
                lines += (int(a) if a != "-" else 0) + (int(d) if d != "-" else 0)
        facts[pr] = dict(
            origin="none" if grp is None else "finding" if (grp.get("issues") or grp.get("findings") or grp.get("fixes")) else "group",
            fixer=fixer_of(grp),
            size="?" if not mb else "S<150" if lines < 150 else "M<600" if lines < 600 else "L>=600",
            product=any(f.startswith(("custom_components/", "blueprints/")) for f in files))
    return facts


def row_group(row: str, groups: dict) -> dict | None:
    """The roster group a delivery row names: of each GROUP_RE match in turn, the longest
    `-`-segment prefix that is a roster member. So a part suffix (`R11-X-p2`, a lower-case
    segment GROUP_NAME reads as part of the id) resolves to its group `R11-X`."""
    for m in GROUP_RE.finditer(row):
        parts = m[1].split("-")
        for k in range(len(parts), 1, -1):
            if "-".join(parts[:k]) in groups:
                return groups["-".join(parts[:k])]
    return None


def fixer_of(grp: dict | None) -> str:
    """The group's fixer model (`roster_lib.group_model`), else "none"."""
    return roster_lib.group_model(grp, "fixer")[0] or "none"


def stratum(by: str, v: dict, facts: dict[int, dict], taught: tuple[str, ...] = (),
            clause_of: dict[str, str] | None = None) -> str:
    if "+" in by:
        return "+".join(stratum(b, v, facts, taught, clause_of) for b in by.split("+"))
    if by == "all":
        return "all"
    if by == "kind":
        return v["reviewer"]
    if by == "class":
        return v["cls"] or ("(merge)" if v["kind"] == "merge" else "(no class)")
    if by == "route":
        return "(merge)" if v["kind"] == "merge" else v["cls"] if v["cls"] in taught else "other"
    if by == "clause":
        if v["kind"] == "merge" or not v["cls"]:
            return "(merge)" if v["kind"] == "merge" else "(no class)"
        return (clause_of or {}).get(v["cls"], f"(untaught) {v['cls']}")
    if by == "prior-merge":
        return "after-a-merge-verdict" if v["prior_merge"] else "no-merge-yet"
    return str(facts[v["pr"]][by]) if v["pr"] in facts else "(unreviewed at T)"


def tally(verdicts: list[dict], a: datetime, b: datetime, key) -> dict[str, dict]:
    out = defaultdict(lambda: dict(prs=set(), verdicts=0, real=0, book=0, caught=set(), first=[]))
    seen = set()
    for v in verdicts:
        first = v["pr"] not in seen
        seen.add(v["pr"])
        if a <= v["t"] < b:
            o = out[key(v)]
            if first:
                o["first"].append(v["kind"] == "merge")
            o["prs"].add(v["pr"])
            o["verdicts"] += 1
            if v["kind"] == "blocked":
                o["real" if v["real"] else "book"] += 1
                if v["real"]:
                    o["caught"].add(v["pr"])
    return out


def fmt(o: dict) -> str:
    n = len(o["prs"])
    r = lambda x: f"{x / n:.2f}" if n else "-"
    return (f"PRs {n} verdicts {o['verdicts']} real {o['real']} ({r(o['real'])}/PR) "
            f"book {o['book']} ({r(o['book'])}/PR) incidence {len(o['caught'])}/{n} ({r(len(o['caught']))}) "
            f"first-pass {sum(o['first'])}/{len(o['first'])}")


def binom_cdf(k: int, n: int, p: float) -> float:
    return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))


def guardrail(verdicts: list[dict], until: datetime, n: int, p0: float, family: str | None = None) -> str:
    """One arm: the last `n` PRs `family` (every seat when None, a kind, or `model:<m>`) reviewed
    before `until`, tested against p0."""
    first, caught = {}, set()
    for v in verdicts:
        if v["t"] < until and (family is None or family == v["reviewer"]
                               or (v.get("model") and family == f"model:{v['model']}")):
            first[v["pr"]] = min(first.get(v["pr"], v["t"]), v["t"])
            if v["real"]:
                caught.add(v["pr"])
    last = sorted(first, key=lambda p: (first[p], p))[-n:]
    arm = family or "all"
    if len(last) < n:
        return f"GUARDRAIL {arm} insufficient: {len(last)} reviewed PRs < N={n}"
    k = sum(p in caught for p in last)
    cdf = binom_cdf(k, n, p0)
    verdict = "would-trip: audit the last reviews with a planted defect" if cdf < ALPHA else "ok"
    return (f"GUARDRAIL {arm} last {n} PRs (first verdict {first[last[0]]:%m-%dT%H:%MZ}..{first[last[-1]]:%m-%dT%H:%MZ}): "
            f"incidence {k}/{n}; P(X<={k}|{n},{p0}) = {cdf:.4f} -> {verdict} (report-only)")


def unclassified(verdicts: list[dict], until: datetime, taught: tuple[str, ...]) -> list[str]:
    """The block words before `until` that are neither real nor taught: to classify, not to count as bookkeeping."""
    return sorted({v["cls"] for v in verdicts if v["t"] < until and v["kind"] == "blocked" and v["cls"]
                   and not v["real"] and v["cls"] not in taught})


def parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", default=str(ROOT))
    ap.add_argument("--remote", default="origin")
    ap.add_argument("--tree", default="origin/main")
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--window", action="append", default=[], metavar="NAME=FROM..UNTIL")
    ap.add_argument("--by", action="append", default=[], metavar="S[+S...]",
                    help="one of " + ", ".join(STRATA) + "; joined with + to cross them")
    ap.add_argument("--roster", metavar="REF:PATH")
    ap.add_argument("--as-of", metavar="T", help="the time the fact strata are taken at; default the latest window's until")
    ap.add_argument("--real-extra", default="", metavar="W[,W...]",
                    help="class words counted REAL beside REAL_CATCH (a sensitivity run)")
    ap.add_argument("--guardrail", action="store_true", help="print the guardrail's arms (widens REAL by REAL_EXTRA)")
    ap.add_argument("--role-clauses", action="store_true",
                    help="print ROLE_VERDICT_CLAUSES resolved against --tree's role contracts")
    ap.add_argument("--self-test", action="store_true")
    return ap


def main(argv: list[str]) -> int:
    ap = parser()
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    repo = Path(a.repo)
    if a.role_clauses:
        wave_text = git(repo, "show", f"{a.tree}:{WAVE_SCRIPT}")
        role = lambda name: git(repo, "show", f"{a.tree}:{ROLES_DIR}/{name}", check=False)
        resolved = role_clause_rows(role_verdict_clauses(wave_text), role)
        for role_name, rows in sorted(resolved.items()):
            print(f"## {role_name}")
            for cls, row in sorted(rows.items()):
                print(f"  {cls:28} {row}")
        if not a.window:
            return 0
    if not a.window:
        ap.error("at least one --window NAME=FROM..UNTIL")
    used = {s for by in a.by for s in by.split("+")}
    if used - set(STRATA):
        ap.error(f"unknown stratum {sorted(used - set(STRATA))}; one of {', '.join(STRATA)}")
    if {"origin", "fixer"} & used and not a.roster:
        ap.error("--by origin|fixer needs --roster REF:PATH")
    if a.fetch:
        git(repo, "fetch", "-q", "--tags", a.remote, *(f"+refs/heads/{f}/*:refs/remotes/{a.remote}/{f}/*"
                                                      for f in ("review", "verdict", "probe")))
    extra = frozenset(w for w in a.real_extra.split(",") if w) | (REAL_EXTRA if a.guardrail else frozenset())
    verdicts, outside = load(repo, a.remote, REAL_CATCH | extra)
    if extra:
        print(f"REAL = the study's list + {', '.join(sorted(extra))}")
    wins = []
    for w in a.window:
        name, span = w.split("=", 1)
        f, u = span.split("..", 1)
        wins.append((name, when(f), when(u)))
    t = when(a.as_of) if a.as_of else max(u for _, _, u in wins)
    facts = pr_facts(repo, a.tree, a.roster, verdicts, t) if FACT_STRATA & used else {}
    print(f"verdicts on the bus: {len(verdicts)}; outside the grammar: {len(outside)}")
    for s in outside:
        print(f"  outside: {s[:100]}")
    taught = verdict_classes(git(repo, "show", f"{a.tree}:{WAVE_SCRIPT}"))
    for k, words in class_sets(taught, REAL_CATCH | extra).items():
        print(f"{k}: {', '.join(words) or '-'}")
    clause_of = tree_clauses(repo, a.tree, taught) if "clause" in used else {}
    for cls, row in sorted(clause_of.items()):
        if row.startswith("UNRESOLVED "):
            print(f"{row} (class {cls})")
    for by in ["all", *a.by]:
        print(f"## {by}")
        rows = {name: tally(verdicts, f, u, lambda v: stratum(by, v, facts, taught, clause_of)) for name, f, u in wins}
        for k in sorted({k for r in rows.values() for k in r}):
            for name, _, _ in wins:
                o = rows[name].get(k) or dict(prs=set(), verdicts=0, real=0, book=0, caught=set(), first=[])
                print(f"  {k:24} {name:6} {fmt(o)}")
    if a.guardrail:
        until = max(u for _, _, u in wins)
        for family, n in (*ARMS, *((f"model:{m}", MODEL_N) for m in sorted({v["model"] for v in verdicts} - {""}))):
            print(guardrail(verdicts, until, n, P0, family))
        print(f"GUARDRAIL unclassified block words (neither real nor taught): "
              f"{', '.join(unclassified(verdicts, until, taught)) or '-'}")
    return 0


def self_test() -> int:
    sys.path.insert(0, str(ROOT / "tests"))
    from throwaway_git import throwaway_git_env, throwaway_git_init
    passed = failed = 0

    def check(name: str, cond: bool) -> None:
        nonlocal passed, failed
        passed, failed = passed + bool(cond), failed + (not cond)
        print(f"{'ok' if cond else 'FAIL'}: {name}")

    # a delivery row's group id is read whole, a lower-case segment included (roster_lib.GROUP_NAME);
    # the upper-case id is the null control
    m = GROUP_RE.search("| 4100 | R11-SEAM-store-cells | merged |")
    check("a delivery row naming a lower-case-segment group reads the whole id",
          bool(m) and m[1] == "R11-SEAM-store-cells")
    m = GROUP_RE.search("| 4062 | R11-CARRY-PREDICT | merged |")
    check("an upper-case group id in a delivery row reads as before (null control)",
          bool(m) and m[1] == "R11-CARRY-PREDICT")
    members = {g: {"group": g} for g in ("R11-CARRY-PREDICT", "R11-SEAM-store-cells", "R11-SEAM-store-p2")}
    got = [(row_group(r, members) or {}).get("group") for r in (
        "| 4100 | R11-CARRY-PREDICT-p2 | merged |", "| 1 | R11-SEAM-store-cells | merged |",
        "| 2 | R11-SEAM-store-p2 |", "| 3 | R11-SEAM-store-p3 |", "| 4 | R9-GONE-p2 then R11-CARRY-PREDICT |",
        "| 5 | R11-CARRY |")]
    check("a delivery row's group is the longest roster-member prefix of a match: a part suffix reads its group, "
          "a member with a lower-case segment reads whole, a later match is read past an unknown one",
          got == ["R11-CARRY-PREDICT", "R11-SEAM-store-cells", "R11-SEAM-store-p2", None,
                  "R11-CARRY-PREDICT", None])
    env = throwaway_git_env()
    with tempfile.TemporaryDirectory() as d:
        R = Path(d)
        throwaway_git_init(R, "-q", "-b", "main")
        g = lambda *x, **k: subprocess.run(["git", "-C", d, *x], capture_output=True, text=True,
                                           check=True, env={**env, **k.get("e", {})}).stdout.strip()
        g("commit", "-q", "--allow-empty", "-m", "root")
        N = {i: f"{i:x}" * 32 for i in range(1, 10)}
        H = "a" * 40

        def verdict(ref: str, subj: str, nonce: str, t: str, pre: str = "") -> str:
            (R / "VERDICT.md").write_text(f"{subj.split(' ', 2)[2]}\n\n{pre}bus-nonce: {nonce}\n")
            g("add", "VERDICT.md")
            par = g("rev-parse", "-q", "--verify", ref) if subprocess.run(
                ["git", "-C", d, "rev-parse", "-q", "--verify", ref], capture_output=True).returncode == 0 else None
            tree = g("write-tree")
            sha = g("commit-tree", tree, *(["-p", par] if par else []), "-m", subj,
                    e={"GIT_COMMITTER_DATE": t, "GIT_AUTHOR_DATE": t})
            g("update-ref", ref, sha)
            return sha

        rv = lambda pr: f"refs/remotes/origin/review/{pr}"
        # PR 1: blocked real (local), then merge, then a re-review after the merge.
        verdict(rv(1), f"verdict: #1 Fix review: blocked {H} harness: class open", N[1], "2026-10-01T01:00:00Z")
        verdict(rv(1), f"verdict: #1 Fix review: merge {H}", N[2], "2026-10-01T02:00:00Z")
        verdict(rv(1), f"verdict: #1 Fix review: merge {H}", N[3], "2026-10-01T03:00:00Z")
        # PR 2: bookkeeping block returned by a cloud probe, then merge.
        s2 = verdict(rv(2), f"verdict: #2 Fix review: blocked {H} carry-missing: no dest", N[4], "2026-10-01T04:00:00Z")
        g("update-ref", f"refs/remotes/origin/probe/rev-2-{N[4][:8]}", s2)
        verdict(rv(2), f"verdict: #2 Fix review: merge {H}", N[5], "2026-10-01T05:00:00Z")
        # PR 3: a real block in the later window; confirmed by a cloud id on verdict/3.
        s3 = verdict(rv(3), f"verdict: #3 Fix review: blocked {H} test-vacuous: x", N[6], "2026-10-02T01:00:00Z")
        vs = g("commit-tree", g("write-tree"), "-m",
               f"verdict: #3\n\nbus-confirmed: cloud-rev-3 (review/3 at {s3})\nbus-model: opus")
        g("update-ref", "refs/remotes/origin/verdict/3", vs)
        # PR 4: a subject shaped outside the grammar, and the same commit reachable from two refs.
        s4 = verdict(rv(4), f"verdict: #4 Fix review: PASS\tmerge {H}", N[7], "2026-10-02T02:00:00Z")
        g("update-ref", rv(44), s4)
        vlist, outside = load(R, "origin", aliases={})
        a, b, c = when("2026-10-01T00:00Z"), when("2026-10-02T00:00Z"), when("2026-10-03T00:00Z")
        e = tally(vlist, a, b, lambda v: "all")["all"]
        check("window E: 2 PRs, 5 verdicts, 1 real, 1 bookkeeping",
              (len(e["prs"]), e["verdicts"], e["real"], e["book"]) == (2, 5, 1, 1))
        check("incidence counts a PR once: 1 of 2", len(e["caught"]) == 1)
        lw = tally(vlist, b, c, lambda v: "all")["all"]
        check("window L: [from, until) excludes E's verdicts", (len(lw["prs"]), lw["real"]) == (1, 1))
        check("an out-of-grammar subject is its own row, never a verdict",
              len(outside) == 1 and "PASS" in outside[0] and all(v["pr"] != 4 for v in vlist))
        check("a commit on two refs is read once", len(outside) == 1)
        kinds = {(v["pr"], v["kind"]): v["reviewer"] for v in vlist}
        check("probe ref rev-<pr>-<nonce8> marks the verdict cloud", kinds[(2, "blocked")] == "cloud")
        check("bus-confirmed cloud-* id marks the verdict cloud", kinds[(3, "blocked")] == "cloud")
        check("no probe and no cloud id reads local", kinds[(1, "blocked")] == "local")
        models = {(v["pr"], v["kind"]): v["model"] for v in vlist}
        check("a verdict/<pr> copy's bus-model: line is the verdict's model; one without it has none (kind-only)",
              models[(3, "blocked")] == "opus" and models[(2, "blocked")] == "" and models[(1, "blocked")] == "")
        pm = tally(vlist, a, b, lambda v: stratum("prior-merge", v, {}))
        check("one re-review after a merge verdict", pm["after-a-merge-verdict"]["verdicts"] == 1)
        check("first-pass: PR 1 opened blocked, PR 2 blocked -> 0 of 2 in E",
              sorted(e["first"]) == [False, False])
        x = tally(vlist, a, c, lambda v: stratum("kind+prior-merge", v, {}))
        check("crossed strata key on both: local+after-a-merge-verdict holds PR 1's re-review",
              x["local+after-a-merge-verdict"]["verdicts"] == 1 and "cloud+no-merge-yet" in x)
        # Perturbation: re-shape PR 2's block out of the grammar -> one fewer bookkeeping block.
        verdict(rv(2), f"verdict: #2 Fix review: blocked {H} carry-missing no colon", N[8], "2026-10-01T06:00:00Z")
        e2 = tally(load(R, "origin", aliases={})[0], a, b, lambda v: "all")["all"]
        check("a class word without its colon is a block of class '' (bookkeeping), not real",
              (e2["book"], e2["real"]) == (2, 1))
        ex = tally(load(R, "origin", REAL_CATCH | {"carry-missing"}, aliases={})[0], a, b, lambda v: "all")["all"]
        check("--real-extra moves a word from bookkeeping to real, and only that word",
              (ex["real"], ex["book"]) == (2, 1))
        check("window: [from, until) excludes a verdict at until (PR 2's block at 04:00)",
              tally(vlist, a, when("2026-10-01T04:00Z"), lambda v: "all")["all"]["verdicts"] == 3)

        # pr_facts: a roster, delivery rows, a merged PR (5) and an unmerged one (6).
        def mk(parent: str | None, files: dict[str, str], msg: str, t: str) -> str:
            ix = {"GIT_INDEX_FILE": str(R / ".git" / "fixture-index")}
            g("read-tree", *([parent.split()[0]] if parent else ["--empty"]), e=ix)
            for path, text in files.items():
                (R / "blob").write_text(text)
                g("update-index", "--add", "--cacheinfo", f"100644,{g('hash-object', '-w', str(R / 'blob'))},{path}", e=ix)
            return g("commit-tree", g("write-tree", e=ix), *(x for q in (parent or "").split() for x in ("-p", q)),
                     "-m", msg, e={**ix, "GIT_COMMITTER_DATE": t, "GIT_AUTHOR_DATE": t})

        lines = lambda n: "".join(f"{i}\n" for i in range(n))
        grp = lambda name, issues, fixer: dict(group=name, issues=issues, model=dict(fixer=fixer))
        # R1-FIX lists fixes alone and is joined only on its resume.branch (PR 7 has no row).
        fix = dict(group="R1-FIX", issues=[], fixes=["f1"], model=dict(fixer="haiku"), resume=dict(branch="fix/r1-fix"))
        # R1-FINDS lists findings alone (PR 8's row); R1-RES is joined on a resume.branch that keeps
        # its -pr (PR 14); R1-EMPTY's empty resume.branch must join no unmerged, unrowed PR.
        more = [dict(group="R1-FINDS", issues=[], findings=["x1"], model=dict(fixer="opus")),
                dict(group="R1-RES", issues=[], model=dict(fixer="gpt"), resume=dict(branch="fix/r1-res-pr")),
                dict(group="R1-EMPTY", issues=[], model=dict(fixer="empty"), resume=dict(branch=""))]
        RP = "ro:ster.json"  # a colon in the path: the roster splits REF:PATH at the first one
        r1 = mk(None, {RP: json.dumps(dict(groups=[grp("R1-FIND", [7], "opus"), grp("R1-GRP", [], "sonnet"), fix, *more]))},
                "roster", "2026-10-01T00:00:00Z")
        r2 = mk(r1, {RP: json.dumps(dict(groups=[grp("R1-FIND", [], "opus"), grp("R1-GRP", [], "sonnet"), fix, *more]))},
                "roster: R1-FIND loses its issues", "2026-10-05T12:00:00Z")
        g("update-ref", "refs/remotes/origin/roster", r2)
        m0 = g("rev-parse", "main")
        m1 = mk(m0, {"dev/programme/delivery/6.md": "| 6 | R1-GRP |\n", "dev/programme/delivery/8.md": "| 8 | R1-FINDS |\n",
                     WAVE_SCRIPT: "const VERDICT_CLASSES = [\n  'harness', 'carry-missing',\n]\n"
                                  "const VERDICT_CLAUSES = {\n  'harness': 'fix-review.md step 2',\n  'carry-missing': null,\n}\n",
                     f"{ROLES_DIR}/fix-review.md": "1. one\n2. two\n",
                     "docs/base.md": lines(300)}, "row 6", "2026-10-01T12:00:00Z")
        c1 = mk(m1, {"custom_components/x.py": lines(20)}, "pr 5 first", "2026-10-02T01:00:00Z")
        c2 = mk(c1, {"custom_components/x.py": lines(160)}, "pr 5 second", "2026-10-02T03:00:00Z")
        m2 = mk(f"{m1} {c2}", {"custom_components/x.py": lines(160)},
                "Merge pull request #5 from tvofi/fix/r1-find", "2026-10-03T00:00:00Z")
        m3 = mk(m2, {"dev/programme/delivery/5.md": "| 5 | R1-FIND |\n"}, "row 5", "2026-10-03T01:00:00Z")
        # PR 7, from branch fix/r1-fix-pr, merged twice: 20 lines, then 700 more.
        e1 = mk(m1, {"docs/a.md": lines(20)}, "pr 7 first", "2026-10-02T02:30:00Z")
        e2 = mk(e1, {"docs/b.md": lines(700)}, "pr 7 second", "2026-10-03T01:30:00Z")
        m4 = mk(f"{m3} {e1}", {"docs/a.md": lines(20)},
                "Merge pull request #7 from tvofi/fix/r1-fix-pr", "2026-10-03T02:00:00Z")
        m5 = mk(f"{m4} {e2}", {"docs/b.md": lines(700)},
                "Merge pull request #7 from tvofi/fix/r1-fix-pr", "2026-10-03T03:00:00Z")
        g("update-ref", "refs/heads/main", m5)
        # PR 6's own delivery row (200 lines) is excluded from its size.
        d1 = mk(m1, {"docs/y.md": lines(20), "dev/programme/delivery/6.md": "| 6 | R1-GRP |\n" + lines(200)},
                "pr 6 first", "2026-10-02T01:00:00Z")
        d2 = mk(d1, {"custom_components/z.py": lines(5)}, "pr 6 second", "2026-10-05T00:00:00Z")
        verdict(rv(5), f"verdict: #5 Fix review: merge {c1}", N[9], "2026-10-02T02:00:00Z")
        verdict(rv(6), f"verdict: #6 Fix review: blocked {d1} harness: x", N[9], "2026-10-02T02:00:00Z")
        verdict(rv(6), f"verdict: #6 Fix review: merge {d2}", N[9], "2026-10-05T01:00:00Z")
        s7 = verdict(rv(7), f"verdict: #7 Fix review: merge {e1}", N[9], "2026-10-02T03:00:00Z")
        vs = g("commit-tree", g("write-tree"), "-m", f"verdict: #7\n\nbus-confirmed: seat-7-cloud (review/7 at {s7})")
        g("update-ref", "refs/remotes/origin/verdict/7", vs)
        # PR 8: reviewed FIRST (09-30) though numbered after 1..7, blocked real; its head is no commit.
        verdict(rv(8), f"verdict: #8 Fix review: blocked {H} harness: x", N[1], "2026-09-30T00:00:00Z")
        # PRs 10-13, unmerged, each on one side of a size cut: 149 lines and a binary file, 150 and a
        # binary file under blueprints/, 599, and 300 deleted plus 300 added. PR 9 ties PR 10's first verdict.
        h10 = mk(m1, {"docs/s10.md": lines(149), "docs/b.bin": "\0bin"}, "pr 10", "2026-10-05T01:00:00Z")
        h11 = mk(m1, {"blueprints/x.yaml": lines(150), "blueprints/x.bin": "\0bin"}, "pr 11", "2026-10-05T01:00:00Z")
        h12 = mk(m1, {"docs/s12.md": lines(599)}, "pr 12", "2026-10-05T01:00:00Z")
        h13 = mk(m1, {"docs/base.md": "".join(f"x{i}\n" for i in range(300))}, "pr 13", "2026-10-05T01:00:00Z")
        h14 = mk(m1, {"docs/s14.md": lines(145)}, "pr 14", "2026-10-05T01:00:00Z")
        verdict(rv(9), f"verdict: #9 Fix review: merge {H}", N[2], "2026-10-05T02:00:00Z")
        verdict(rv(10), f"verdict: #10 Fix review: blocked {h10} harness: x", N[2], "2026-10-05T02:00:00Z")
        s11 = verdict(rv(11), f"verdict: #11 Fix review: merge {h11} harness: a class on a merge", N[3], "2026-10-05T03:00:00Z")
        g("tag", f"archive/probe/rev-11-{N[3][:8]}", s11)
        g("update-ref", "refs/remotes/origin/probe/not-a-return", s11)
        g("update-ref", rv(12), mk(None, {"NOTE.md": "x"}, "note: a review-ref commit that is no verdict",
                                   "2026-10-05T03:30:00Z"))
        verdict(rv(12), f"verdict: #12 Fix review: merge {h12}", N[4], "2026-10-05T04:00:00Z")
        verdict(rv(13), f"verdict: #13 Fix review: merge {h13}", N[5], "2026-10-05T05:00:00Z")
        # PR 14's verdict commit carries no VERDICT.md (so no nonce).
        g("update-ref", rv(14), mk(None, {}, f"verdict: #14 Fix review: merge {h14}", "2026-10-05T06:00:00Z"))
        # Main grows: PR 14 merged from fix/r1-res-pr with 10 lines the merge itself adds. Also an
        # octopus merge naming PR 10 (700 lines on its side x1); a two-parent merge whose subject
        # holds a tab; a one-parent commit subject-shaped like a PR merge (12).
        m6 = mk(f"{m5} {h14}", {"docs/s14.md": lines(145), "docs/resolution.md": lines(10)},
                "Merge pull request #14 from tvofi/fix/r1-res-pr", "2026-10-05T06:30:00Z")
        x1 = mk(m1, {"docs/oct.md": lines(700)}, "x1", "2026-10-05T01:00:00Z")
        x2 = mk(m1, {"docs/oct2.md": lines(1)}, "x2", "2026-10-05T01:00:00Z")
        m7 = mk(f"{m6} {x1} {x2}", {"docs/oct.md": lines(700), "docs/oct2.md": lines(1)},
                "Merge pull request #10 from tvofi/fix/octopus", "2026-10-05T07:00:00Z")
        y1 = mk(m1, {"docs/y1.md": lines(1)}, "y1", "2026-10-05T01:00:00Z")
        m8 = mk(f"{m7} {y1}", {"docs/y1.md": lines(1)}, "Merge branch\t'y1'", "2026-10-05T07:30:00Z")
        m9 = mk(m8, {"docs/z.md": lines(1)}, "Merge pull request #12 from tvofi/fix/one-parent", "2026-10-05T08:00:00Z")
        g("update-ref", "refs/heads/main", m9)
        fv = load(R, "origin", aliases={})[0]
        check("bus-confirmed *-cloud id marks the verdict cloud",
              [v["reviewer"] for v in fv if v["pr"] == 7] == ["cloud"])
        check("as of: --tree resolves to its first-parent commit (m1), never side-branch c2 dated nearer T",
              as_of(R, "main", when("2026-10-02T12:00Z")) == m1)
        f4 = pr_facts(R, "main", f"refs/remotes/origin/roster:{RP}", fv, when("2026-10-04T00:00Z"))
        f6 = pr_facts(R, "main", f"refs/remotes/origin/roster:{RP}", fv, when("2026-10-06T00:00Z"))
        fb = pr_facts(R, "main", f"refs/remotes/origin/roster:{RP}", fv, when("2026-10-02T12:00Z"))
        check("origin: a group listing issues is finding, one listing none is group",
              (f4[5]["origin"], f4[6]["origin"]) == ("finding", "group"))
        check("fixer: the joined group's model.fixer, opus for 5 and sonnet for 6",
              (f4[5]["fixer"], f4[6]["fixer"]) == ("opus", "sonnet"))
        check("fixer: a string model is the fixer model (R10-REPLAY-OPEN-LOG's \"sonnet\"); null: the dict reads its fixer key, none reads none",
              (fixer_of({"model": "sonnet"}), fixer_of({"model": {"fixer": "opus"}}), fixer_of({"model": {}}), fixer_of(None))
              == ("sonnet", "opus", "none", "none"))
        check("fixer: a group holding only the legacy fixerModel reads it (R10-THERMAL-POWER-OPTION's \"opus\"), as cloud_dispatch dispatches it",
              fixer_of({"model": None, "fixerModel": "opus"}) == "opus")
        # census: every group of every roster in the tree reads one fixer model through both readers
        import importlib.util
        spec = importlib.util.spec_from_file_location("cloud_dispatch", Path(__file__).with_name("cloud_dispatch.py"))
        cd = importlib.util.module_from_spec(spec)
        sys.modules["cloud_dispatch"] = cd
        spec.loader.exec_module(cd)

        def dispatched(g):
            try:
                return cd.resolve_model("fixer", g)[0]
            except cd.Refusal:
                return "none"
        every = [g for r in sorted((ROOT / roster_lib.ROSTERS_DIR).glob("wave-r*-groups.json"))
                 for g in json.loads(r.read_text())["groups"]]
        shapes = {(type(g.get("model")).__name__, "fixerModel" in g) for g in every}
        check(f"census: the fixer model review_strength strata read is the one cloud_dispatch runs, for all {len(every)} roster groups",
              {("dict", True), ("str", False), ("NoneType", True)} <= shapes
              and [g["group"] for g in every if fixer_of(g) != dispatched(g)] == [])
        check("size: merged PR 5 reads its merge diff (160 lines, M<600); unmerged 6 its verdict head (20, S<150)",
              (f4[5]["size"], f4[6]["size"]) == ("M<600", "S<150"))
        check("product: 5 touches custom_components/, 6 only docs/",
              (f4[5]["product"], f4[6]["product"]) == (True, False))
        check("as of: a verdict after T moves no fact (6's later head is product, read only after it)",
              f6[6]["product"] is True and f4[6]["product"] is False)
        check("size: PR 7 merged twice reads its newest merge (700 lines, L>=600)", f4[7]["size"] == "L>=600")
        check("join: merge branch fix/r1-fix-pr, -pr stripped, finds R1-FIX's resume.branch (fixer haiku)",
              f4[7]["fixer"] == "haiku")
        check("origin: a group listing fixes alone is finding", f4[7]["origin"] == "finding")
        check("as of: the roster is read at T (R1-FIND loses its issues after 10-05T12)",
              f6[5]["origin"] == "group")
        check("as of: --tree is read at T (before the merge, 5 reads its verdict head and no row)",
              (fb[5]["size"], fb[5]["origin"]) == ("S<150", "none"))

        # The sweep's cases (dev/audit/harnesses/r10_review_strength_mutants.py): each pins one
        # ordering, branch or threshold a one-node mutant moved while every check above passed.
        T6 = when("2026-10-06T00:00Z")
        RR = f"refs/remotes/origin/roster:{RP}"
        quiet = io.StringIO()
        with contextlib.redirect_stdout(quiet):
            f6 = pr_facts(R, "main", RR, fv, T6)
            f5 = pr_facts(R, "main", RR, fv, when("2026-10-05T01:00Z"))
            fn = pr_facts(R, "main", None, fv, T6)
        check("size: 149 lines plus a binary file is S<150, 150 plus one is M<600, 599 is M<600, 300+300 changed is L>=600",
              [f6[p]["size"] for p in (10, 11, 12, 13)] == ["S<150", "M<600", "M<600", "L>=600"])
        check("size: a head that is no commit is '?'", f6[8]["size"] == "?")
        check("product: blueprints/ is product (11), docs/ is not (12)", (f6[11]["product"], f6[12]["product"]) == (True, False))
        check("origin: a group listing findings alone is finding (8, R1-FINDS)", f6[8]["origin"] == "finding")
        check("merge join: only a two-parent PR merge is a merge; an octopus naming 10 and a one-parent 12 are not",
              (f6[10]["size"], f6[12]["size"]) == ("S<150", "M<600"))
        check("size: a merged PR reads its branch's diff, not the 10 lines its merge commit adds (14: 145, S<150)",
              f6[14]["size"] == "S<150")
        check("join: merge branch fix/r1-res-pr matches a resume.branch that keeps its -pr (14: fixer gpt)",
              f6[14]["fixer"] == "gpt")
        check("join: an empty resume.branch joins no unmerged PR (1: origin none)", f6[1]["origin"] == "none")
        check("as of: a verdict exactly at T is after T (6's 10-05T01 head is not read at 10-05T01)",
              f5[6]["product"] is False)
        check("no roster: every origin is none, the fixer none, and the roster prints '-'",
              {x["origin"] for x in fn.values()} == {"none"} and {x["fixer"] for x in fn.values()} == {"none"}
              and quiet.getvalue().splitlines()[2] == f"facts as of 2026-10-06T00:00Z: tree {m9[:12]} roster -")
        check("facts print the tree and roster resolved at T, 12 hex each",
              quiet.getvalue().splitlines()[0]
              == f"facts as of 2026-10-06T00:00Z: tree {m9[:12]} roster {r2[:12]}")
        try:
            pr_facts(R, "main", "refs/remotes/origin/roster:missing.json", fv, T6)
            check("a roster path that is not in the roster ref refuses", False)
        except subprocess.CalledProcessError:
            check("a roster path that is not in the roster ref refuses", True)
        try:
            as_of(R, "main", when("2000-01-01T00:00Z"))
            check("as of: a ref with no commit at or before T refuses", False)
        except SystemExit as exc:
            check("as of: a ref with no commit at or before T refuses", "has no commit" in str(exc))
        vv = {(v["pr"], v["kind"]): v for v in fv}
        check("cloud: an archive/probe tag marks the verdict cloud (11)", vv[(11, "merge")]["reviewer"] == "cloud")
        check("real: a class word on a MERGE verdict is never a real block (11)", vv[(11, "merge")]["real"] is False)
        check("a verdict commit without VERDICT.md is still read (14, no nonce)", (14, "merge") in vv)
        check("a review-ref commit that is no verdict and a non-return probe ref leave the outside row alone",
              len(load(R, "origin", aliases={})[1]) == 1)
        check("window: [from, until) includes a verdict exactly at from (3's block at 10-02T01)",
              tally(vlist, when("2026-10-02T01:00Z"), c, lambda v: "all")["all"]["real"] == 1)
        tz = os.environ.get("TZ")
        os.environ["TZ"] = "EST+5"
        time.tzset()
        try:
            check("a Z stamp is UTC whatever the local zone", when("2026-10-01T00:00Z").hour == 0)
        finally:
            os.environ.pop("TZ") if tz is None else os.environ.__setitem__("TZ", tz)
            time.tzset()
        study = (ROOT / "dev/audit/rounds/round10/D13/yield-probe.md").read_text()
        listed = re.search(r"^- The real-catch list: (.*?)\.$", study, re.M | re.S)
        check("REAL_CATCH is the study record's real-catch list plus code-defect (#4511/#5465)",
              listed is not None and set(re.findall(r"`([^`]+)`", listed[1])) | {"code-defect"} == set(REAL_CATCH))
        live_vc = verdict_classes((ROOT / WAVE_SCRIPT).read_text())
        check("every taught VERDICT_CLASSES word is judged in REAL_CATCH or BOOKKEEPING_CLASSES (#5465)",
              set(live_vc) <= (REAL_CATCH | BOOKKEEPING_CLASSES))
        # #5343: blocked verdict published only on probe/pre-<pr>-<sha8> (with code-defect or no class) is read once;
        # a non-numeric topic probe/pre-topic-<sha8> is skipped without crashing.
        (R / "VERDICT.md").write_text(f"Fix review: blocked {H} code-defect: bad branch\n")
        g("add", "VERDICT.md")
        s_pre = g("commit-tree", g("write-tree"), "-m", "probe result",
                  e={"GIT_COMMITTER_DATE": "2026-10-02T03:00:00Z", "GIT_AUTHOR_DATE": "2026-10-02T03:00:00Z"})
        g("update-ref", "refs/remotes/origin/probe/pre-55-12345678", s_pre)
        (R / "VERDICT.md").write_text(f"Fix review: blocked {H}\n")
        g("add", "VERDICT.md")
        s_pre_nc = g("commit-tree", g("write-tree"), "-m", "probe result noclass",
                     e={"GIT_COMMITTER_DATE": "2026-10-02T04:00:00Z", "GIT_AUTHOR_DATE": "2026-10-02T04:00:00Z"})
        g("update-ref", "refs/remotes/origin/probe/pre-56-abcdef01", s_pre_nc)
        g("update-ref", "refs/remotes/origin/probe/pre-my-topic-12345678", s_pre_nc)
        vp, _ = load(R, "origin", aliases={})
        p55 = [v for v in vp if v["pr"] == 55]
        p56 = [v for v in vp if v["pr"] == 56]
        check("probe/pre-<pr>-<sha8>: code-defect block is read as real cloud block (#5343/#5465)",
              len(p55) == 1 and p55[0]["kind"] == "blocked" and p55[0]["cls"] == "code-defect"
              and p55[0]["real"] is True and p55[0]["reviewer"] == "cloud")
        check("probe/pre-<pr>-<sha8>: classless block is read as bookkeeping block (#5343)",
              len(p56) == 1 and p56[0]["kind"] == "blocked" and p56[0]["cls"] == ""
              and p56[0]["real"] is False and p56[0]["reviewer"] == "cloud")
        check("probe/rev-2-<nonce8> already on review/2 is not double-counted (#5343)",
              len([v for v in vp if v["pr"] == 2 and v["kind"] == "blocked"]) == 2)
        for _tr in ("refs/remotes/origin/probe/pre-55-12345678",
                    "refs/remotes/origin/probe/pre-56-abcdef01",
                    "refs/remotes/origin/probe/pre-my-topic-12345678"):
            g("update-ref", "-d", _tr)
        _self_test_main(R, d, m9, r2, RP, check)
        d0 = parser().parse_args([])
        check("defaults: --repo is the checkout the tool runs from, --tree origin/main, --remote origin",
              (d0.repo, d0.tree, d0.remote) == (str(ROOT), "origin/main", "origin"))
        check("first-pass: a PR whose first verdict precedes the window is no first pass in it (6's merge alone)",
              tally(fv, when("2026-10-05T00:30Z"), when("2026-10-05T01:30Z"), lambda v: "all")["all"]["first"] == [])
        check("defaults: --remote is the option's name", parser().parse_args(["--remote", "up"]).remote == "up")
        check("tally: a verdict outside the window keys no row (10-05T03:30..04:30 holds 12's merge alone)",
              set(tally(fv, when("2026-10-05T03:30Z"), when("2026-10-05T04:30Z"),
                        lambda v: stratum("class", v, {}))) == {"(merge)"})
        _self_test_seams(R, g, mk, verdict, lines, m1, RP, r2, check)
        _self_test_vocabulary(R, g, verdict, check)
        _self_test_guardrail(R, verdict, check)
        _self_test_clause(R, d, mk, verdict, check)
    print(f"review_strength self-test: {passed + failed} checks, {failed} failed")
    return 1 if failed else 0


def _self_test_clause(R: Path, d: str, mk, verdict, check) -> None:
    """--by clause: a block's class reads as the contract clause the wave script's VERDICT_CLAUSES names."""
    H = "c" * 40
    words = ("harness", "carry-missing", "conflict", "claims", "version", "null-control", "x0", "b9", "r5")
    lit = "const VERDICT_CLASSES = [\n  " + ", ".join(f"'{w}'" for w in words) + ",\n]\n"
    # Decoys a looser extractor reads: another *_CLAUSES object, the name after a non-`const` word,
    # and a comment's quoted pair inside the literal.
    decoy = "const ROOT_CLAUSES = {\n  'harness': 'fix-review.md step 9',\n}\nKonst VERDICT_CLAUSES = { 'harness': 'x.md step 1' }\n"
    clauses = (decoy + "const VERDICT_CLAUSES = {\n  // never 'harness': 'fix-review.md step 1'\n"
               "  'harness': 'fix-review.md step 2',\n  'carry-missing': 'fix-review.md step 10',\n"
               "  'conflict': null,\n  'claims': 'fix-review.md step 4',\n"
               "  'version': 'nobody.md step 5',\n  'null-control': 'fix-review.md Preamble',\n"
               "  'x0':null,\n  'b9': 'sub/fix-review.md step 2',\n  'r5': null,\n  '9lives': null,\n}\n")
    role = "Preamble\n1. one\n2. two\n10. ten\n   4. an indented four is no step\n4) nor is this\n"
    t0 = mk(None, {WAVE_SCRIPT: lit + clauses, f"{ROLES_DIR}/fix-review.md": role}, "clause tree", "2026-07-01T00:00:00Z")
    got = verdict_clauses(lit + clauses, words)
    check("verdict_clauses reads only the VERDICT_CLAUSES literal: a decoy object, a non-const name and a comment's pair are not read",
          got == {"harness": "fix-review.md step 2", "carry-missing": "fix-review.md step 10", "conflict": None,
                  "claims": "fix-review.md step 4", "version": "nobody.md step 5", "null-control": "fix-review.md Preamble",
                  "x0": None, "b9": "sub/fix-review.md step 2", "r5": None})
    for why, text, taught in (("no VERDICT_CLAUSES literal", lit, words),
                              ("a taught class with no key", lit + clauses, (*words, "other")),
                              ("a key no class teaches", lit + clauses, words[:-1]),
                              ("a class keyed twice", lit + clauses.replace("'conflict': null", "'harness': null, 'conflict': null"), words),
                              ("a key that does not open with a lowercase letter", lit + clauses.replace("'conflict'", "'Xconflict'"), words),
                              ("a value that is neither a quoted clause nor null", lit + clauses.replace("'r5': null", "'r5': nul"), words)):
        try:
            verdict_clauses(text, taught)
            check(f"verdict_clauses refuses {why}", False)
        except SystemExit as e:
            check(f"verdict_clauses refuses {why}", "VERDICT_CLAUSES" in str(e))
    six = ("zz", "aa", "mm", "kk", "bb", "yy")
    twice = "".join(f"  '{w}': null,\n" for w in ("r5", "harness", "x0", "conflict", "b9", "claims"))
    for why, text, taught, want in (
            ("each taught class with no key, sorted", lit + clauses, (*words, *six), "missing ['aa', 'bb', 'kk', 'mm', 'yy', 'zz'], untaught [], twice []"),
            ("each key no class teaches, sorted", lit + clauses.replace("  'x0':null,", "".join(f"  '{w}': null,\n" for w in six) + "  'x0':null,"),
             words, "missing [], untaught ['aa', 'bb', 'kk', 'mm', 'yy', 'zz'], twice []"),
            ("each class keyed twice and no other, sorted", lit + clauses.replace("  'x0':null,", twice + "  'x0':null,"), words,
             "missing [], untaught [], twice ['b9', 'claims', 'conflict', 'harness', 'r5', 'x0']")):
        try:
            verdict_clauses(text, taught)
            check(f"verdict_clauses' refusal names {why}", False)
        except SystemExit as e:
            check(f"verdict_clauses' refusal names {why}", str(e).endswith(want))
    numbered = "1. one\n01. a\n0. b\n9. c\n19. d\n4) e\n5.f\n"
    got = clause_rows({c: c for c in ("x.md step 1", "x.md step 9", "x.md step 19", "x.md step 01", "x.md step 0", "x.md step 4",
                                      "x.md step 5", "[.md step 1", "xXmd step 1")}, lambda name: numbered)
    check("clause_rows: steps 1, 9 and 19 resolve on a line opening `N. `; a leading zero, step 0, `4)`, `5.f`, a role "
          "name opening with a bracket and one with no `.md` do not",
          [c for c, row in got.items() if row == c] == ["x.md step 1", "x.md step 9", "x.md step 19"]
          and all(row in (c, f"UNRESOLVED {c}") for c, row in got.items()))
    check("stratum: --by clause with no map reads a block's word as untaught, never a crash",
          stratum("clause", dict(kind="blocked", cls="x"), {}) == "(untaught) x")
    rv = lambda pr: f"refs/remotes/origin/review/{pr}"
    blocks = (("harness", 60), ("harness", 61), ("carry-missing", 60), ("conflict", 62), ("defect", 62),
              ("claims", 63), ("version", 63), ("null-control", 63))
    for i, (cls, pr) in enumerate(blocks):
        verdict(rv(pr), f"verdict: #{pr} Fix review: blocked {H} {cls}: x", f"{60 + i:02d}" * 16, f"2026-07-01T{i + 1:02d}:00:00Z")
    verdict(rv(64), f"verdict: #64 Fix review: blocked {H}", "70" * 16, "2026-07-01T12:00:00Z")
    for i, pr in enumerate((60, 61)):
        verdict(rv(pr), f"verdict: #{pr} Fix review: merge {H}", f"{80 + i:02d}" * 16, f"2026-07-02T0{i + 1}:00:00Z")

    def run(*argv: str) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            try:
                rc = main(["--repo", d, "--tree", t0, *argv])
            except SystemExit as exc:
                rc = exc.code
        return rc, out.getvalue()

    rc, text = run("--window", "P=2026-07-01T00:00Z..2026-07-02T00:00Z", "--window", "M=2026-07-02T00:00Z..2026-07-03T00:00Z",
                   "--by", "clause")
    rows = {}
    for line in text.split("## clause\n")[-1].splitlines():
        m = re.match(r"  (.*?)\s+([PM])\s+PRs (\d+) verdicts (\d+) real (\d+) \(\S+\) book (\d+) ", line)
        if m:
            rows[(m[1], m[2])] = tuple(int(x) for x in m.groups()[2:])
    check("--by clause: the planted harness blocks count on the row of the clause the map names (2 PRs, 2 verdicts, 2 real)",
          rc == 0 and rows.get(("fix-review.md step 2", "P")) == (2, 2, 2, 0))
    check("--by clause: a two-digit step resolves and counts its bookkeeping block",
          rows.get(("fix-review.md step 10", "P")) == (1, 1, 0, 1))
    check("--by clause: a class mapped to null, an untaught word, a block naming no class and a merge each keep their own row",
          rows.get(("(no clause) conflict", "P")) == (1, 1, 0, 1) and rows.get(("(untaught) defect", "P")) == (1, 1, 1, 0)
          and rows.get(("(no class)", "P")) == (1, 1, 0, 1) and rows.get(("(merge)", "M")) == (2, 2, 0, 0))
    check("--by clause: a step the role file does not number, a role file that does not exist and a section name read UNRESOLVED",
          all(rows.get((f"UNRESOLVED {c}", "P")) == (1, 1, 0, 1) for c in
              ("fix-review.md step 4", "nobody.md step 5", "fix-review.md Preamble"))
          and all(f"UNRESOLVED {c} (class {w})\n" in text for c, w in
                  (("fix-review.md step 4", "claims"), ("nobody.md step 5", "version"), ("fix-review.md Preamble", "null-control"))))
    heads = [f"UNRESOLVED {c} (class {w})\n" for c, w in (("sub/fix-review.md step 2", "b9"), ("fix-review.md step 4", "claims"),
                                                          ("fix-review.md Preamble", "null-control"), ("nobody.md step 5", "version"))]
    check("--by clause: each UNRESOLVED clause is printed once, before the first section, in class order",
          all(text.count(h) == 1 for h in heads) and "".join(heads) in text.split("## all\n")[0])
    check("--by clause, the null control: a merges-only window prints 0 verdicts on every clause row, never a missing row",
          all(v == (0, 0, 0, 0) for (k, w), v in rows.items() if w == "M" and k != "(merge)")
          and sum(1 for (k, w) in rows if w == "M" and "step" in k) == 4)
    check("--by clause crosses with another stratum (kind+clause)",
          "local+fix-review.md step 2" in run("--window", "P=2026-07-01T00:00Z..2026-07-02T00:00Z", "--by", "kind+clause")[1])
    t1 = mk(None, {WAVE_SCRIPT: lit}, "no clause map", "2026-07-01T00:00:00Z")
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        try:
            rc = main(["--repo", d, "--tree", t1, "--window", "P=2026-07-01T00:00Z..2026-07-02T00:00Z", "--by", "clause"])
        except SystemExit as exc:
            rc = exc.code
    check("--by clause on a tree whose wave script has no VERDICT_CLAUSES refuses, never an unread zero",
          "no VERDICT_CLAUSES" in str(rc) and "## clause" not in out.getvalue())
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = main(["--repo", d, "--tree", t1, "--window", "P=2026-07-01T00:00Z..2026-07-02T00:00Z", "--by", "class"])
    check("a tree with no VERDICT_CLAUSES still reads every other stratum", rc == 0 and "## class" in out.getvalue())
    live_text = (ROOT / WAVE_SCRIPT).read_text()
    live = verdict_classes(live_text)
    live_rows = clause_rows(verdict_clauses(live_text, live),
                            lambda name: (ROOT / ROLES_DIR / name).read_text() if (ROOT / ROLES_DIR / name).is_file() else None)
    check("the live map: every taught class has one key, and every clause it names resolves in the role contract",
          set(live_rows) == set(live) and not [r for r in live_rows.values() if r.startswith("UNRESOLVED")])
    check("the live map: harness names fix-review.md step 2; other and code-defect name no clause; conflict names step 13; machinery classes print machinery",
          live_rows["harness"] == "fix-review.md step 2" and live_rows["other"] == "(no clause) other"
          and live_rows["code-defect"] == "(no clause) code-defect"
          and live_rows["conflict"] == "fix-review.md step 13"
          and live_rows["carry"] == "fix-review.md step 10"
          and live_rows["red-unanswered"] == "fix-review.md step 11"
          and live_rows["contract"] == "fix-review.md step 19"
          and all(live_rows[w] == "machinery" for w in (
              "absorb-verify", "body", "ci-cancelled", "ci-pending", "ci-red", "ci-wait",
              "class-ratchet-red", "preflight-mismatch", "seat-refused", "ungated")))
    check("clause_rows: machinery resolves to machinery; null and Preamble stay distinct (null/negative controls)",
          clause_rows({"a": "machinery", "b": None, "c": "fix-review.md Preamble"}, lambda _: "1. one\n")
          == {"a": "machinery", "b": "(no clause) b", "c": "UNRESOLVED fix-review.md Preamble"})
    for why, bad in (
            ("no ROLE_VERDICT_CLAUSES literal", "const X = {}\n"),
            ("unterminated ROLE_VERDICT_CLAUSES", "const ROLE_VERDICT_CLAUSES = { 'a.md': { 'x': 'a.md step 1' }\n"),
            ("empty ROLE_VERDICT_CLAUSES", "const ROLE_VERDICT_CLAUSES = {}\n"),
            ("duplicate role", "const ROLE_VERDICT_CLAUSES = {\n  'a.md': { 'x': 'a.md step 1' },\n  'a.md': { 'y': 'a.md step 2' },\n}\n"),
            ("duplicate class key", "const ROLE_VERDICT_CLAUSES = {\n  'a.md': { 'x': 'a.md step 1', 'x': 'a.md step 2' },\n}\n")):
        try:
            role_verdict_clauses(bad)
            check(f"role_verdict_clauses refuses {why}", False)
        except SystemExit as e:
            check(f"role_verdict_clauses refuses {why}", "ROLE_VERDICT_CLAUSES" in str(e))
    r_decoy = ("// const ROLE_VERDICT_CLAUSES = { 'bad.md': { 'x': 'bad.md step 1' } }\n"
               "const ROLE_VERDICT_CLAUSES = {\n  // don't flip string state\n"
               "  'a.md': {\n    'x': 'a.md step 1',\n    'y': 'a.md step 99',\n  },\n}\n")
    r_parsed = role_verdict_clauses(r_decoy)
    r_res = role_clause_rows(r_parsed, lambda _: "1. one\n")
    check("role_verdict_clauses handles comments with apostrophes and resolves valid vs missing steps",
          r_res == {"a.md": {"x": "a.md step 1", "y": "UNRESOLVED a.md step 99"}})
    live_roles = role_clause_rows(
        role_verdict_clauses(live_text),
        lambda name: (ROOT / ROLES_DIR / name).read_text() if (ROOT / ROLES_DIR / name).is_file() else None)
    check("live ROLE_VERDICT_CLAUSES covers design-review, plan-review and verifier with zero UNRESOLVED",
          set(live_roles) == {"design-review.md", "plan-review.md", "verifier.md"}
          and all(not v.startswith("UNRESOLVED") for rows_ in live_roles.values() for v in rows_.values()))
    t_rc = mk(None, {WAVE_SCRIPT: live_text,
                     **{f"{ROLES_DIR}/{name}": (ROOT / ROLES_DIR / name).read_text()
                        for name in ("design-review.md", "plan-review.md", "verifier.md")}},
              "role clauses tree", "2026-07-02T00:00:00Z")
    out_rc = io.StringIO()
    with contextlib.redirect_stdout(out_rc):
        rc_roles = main(["--repo", d, "--tree", t_rc, "--role-clauses"])
    check("--role-clauses prints all three role sections standalone",
          rc_roles == 0 and all(f"## {name}\n" in out_rc.getvalue()
                                for name in ("design-review.md", "plan-review.md", "verifier.md")))


def _self_test_vocabulary(R: Path, g, verdict, check) -> None:
    """The archived bus (prune_refs.py's tags) and the vocabulary read from the wave script."""
    H = "b" * 40
    n = len(load(R, "origin", aliases={})[0])
    s40 = verdict("refs/tags/archive/review/40", f"verdict: #40 Fix review: blocked {H} defect: x",
                  "40" * 16, "2026-08-01T00:00:00Z")
    vs = g("commit-tree", g("write-tree"), "-m", f"verdict: #40\n\nbus-confirmed: cloud-40 (review/40 at {s40})")
    g("update-ref", "refs/tags/archive/verdict/40", vs)
    got = [v for v in load(R, "origin", aliases={})[0] if v["pr"] == 40]
    check("a review ref archived as archive/review/<pr> is still read, once",
          len(got) == 1 and len(load(R, "origin", aliases={})[0]) == n + 1)
    check("its archive/verdict/<pr> copy's cloud id still marks it cloud", got[0]["reviewer"] == "cloud")
    # Decoys before the literal, each read by a looser extractor: another *_CLASSES list, the name in a
    # comment and after a non-`const` word; inside it, a comment's apostrophe, a word opening with a
    # digit, and words holding each digit.
    decoy = ("Konst VERDICT_CLASSES = ['k1']\n// VERDICT_CLASSES = ['c1']\nconst ROOT_CLASSES = ['r1']\n"
             "const VERDICT_CLASSES = [\n  // the wave's own words, never '9lives'\n  'r0', 'x5', 'b9', 'a-b',\n]\n")
    check("verdict_classes reads only the VERDICT_CLASSES literal, and only its quoted words opening with a letter",
          verdict_classes(decoy) == ("r0", "x5", "b9", "a-b"))
    # Eight and six words each, given out of order: a set's iteration order matching sorted order by chance
    # is then about 1 in 40320 and 1 in 720, where two words match it every other run.
    letters = "abcdefghijklmn"
    check("class sets are sorted", class_sets(tuple(reversed(letters)), frozenset("hgfedcbazy"))
          == {"taught real": list("abcdefgh"), "taught bookkeeping": list("ijklmn"), "untaught real": ["y", "z"]})
    check("route crosses with another stratum (kind+route)",
          stratum("kind+route", dict(kind="blocked", cls="conflict", reviewer="local"), {}, ("conflict",))
          == "local+conflict")
    # A bus-confirmed copy or a verdict commit under any other archive family is not the bus.
    s41 = verdict("refs/tags/archive/handoff/41", f"verdict: #41 Fix review: merge {H}", "41" * 16, "2026-08-01T00:00:00Z")
    s43 = verdict("refs/remotes/origin/review/43", f"verdict: #43 Fix review: merge {H}", "43" * 16, "2026-08-01T00:00:00Z")
    g("update-ref", "refs/tags/archive/other/43",
      g("commit-tree", g("write-tree"), "-m", f"verdict: #43\n\nbus-confirmed: cloud-43 (review/43 at {s43})"))
    got = {v["pr"]: v for v in load(R, "origin", aliases={})[0]}
    check("a verdict commit under another archive family (archive/handoff/) is not read", 41 not in got and s41)
    check("a bus-confirmed copy under another archive family (archive/other/) marks nothing cloud",
          got[43]["reviewer"] == "local")
    try:
        verdict_classes("const VERDICT_RE = 1\n")
        check("a wave script without VERDICT_CLASSES refuses", False)
    except SystemExit as e:
        check("a wave script without VERDICT_CLASSES refuses", "no VERDICT_CLASSES" in str(e))
    live = verdict_classes((ROOT / WAVE_SCRIPT).read_text())
    sets = class_sets(live, REAL_CATCH)
    check("the live vocabulary is read: harness and conflict are taught, defect is not",
          {"harness", "conflict"} <= set(live) and "defect" not in live)
    check("class sets: taught real and untaught real are REAL_CATCH; taught bookkeeping shares no word with it",
          set(sets["taught real"]) | set(sets["untaught real"]) == REAL_CATCH
          and not set(sets["taught bookkeeping"]) & REAL_CATCH and "conflict" in sets["taught bookkeeping"])
    route = lambda kind, cls: stratum("route", dict(kind=kind, cls=cls), {}, live)
    check("route: a taught word is itself, an untaught one other, a merge (merge)",
          (route("blocked", "conflict"), route("blocked", "defect"), route("merge", "harness")) == ("conflict", "other", "(merge)"))


def _self_test_seams(R: Path, g, mk, verdict, lines, m1: str, RP: str, r2: str, check) -> None:
    """PRs 16-18: the literal, regex, ref-scope and merge-walk seams the mutation sweep found unpinned."""
    rv = lambda pr: f"refs/remotes/origin/review/{pr}"
    N16, N17 = "09abcdef1234567876543210fedcba98", "90fedcba" * 4
    # PR 16: 145 lines plus one each in files a prefix cut would wrongly read: the delivery
    # exclusion and the product prefixes all hold at their trailing '/'. And tests/ and tools/
    # are top-level directories outside the product (150 lines, M<600, not product).
    h16 = mk(m1, {"docs/s16.md": lines(145), "dev/programme/delivery.md": lines(1), "tests/t16.py": lines(1),
                  "tools/t16.py": lines(1), "custom_components.md": lines(1), "blueprints.md": lines(1)},
             "pr 16", "2026-10-05T01:00:00Z")
    # Its VERDICT.md quotes another nonce mid-line before its own; its nonce holds a 0 and a 9, and
    # its first 8 hex recur nowhere in it, so only nonce[:8] matches the probe ref.
    s16 = verdict(rv(16), f"verdict: #16 Fix review: merge {h16}", N16, "2026-10-05T09:00:00Z",
                  pre=f"quoting bus-nonce: {'1' * 32}\n")
    g("update-ref", f"refs/remotes/origin/probe/rev-16-{N16[:8]}", s16)
    # PR 17: local; every decoy below names it but sits outside the shape or scope the tool reads.
    h17 = mk(m1, {"docs/s17b.md": lines(5)}, "pr 17", "2026-10-05T01:00:00Z")
    s17 = verdict(rv(17), f"verdict: #17 Fix review: merge {h17}", N17, "2026-10-05T09:30:00Z")
    verdict(rv(17), f"verdict: #17 Fix review: blocked {h17} harness: after", N17, "2026-10-05T11:00:00Z")
    vs = g("commit-tree", g("write-tree"), "-m",
           f"verdict: #17\n\nbus-confirmed: clou9-xcloud (review/17 at {s17})\n"
           f"quoted bus-confirmed: cloud-17 (review/17 at {s17})")
    g("update-ref", "refs/remotes/origin/verdict/17", vs)
    for decoy in (f"refs/remotes/origin/probe/dev-17-{N17[:8]}", f"refs/remotes/origin/probe/rev-17-{N17[:8]}-old",
                  f"refs/tags/archive/other/rev-17-{N17[:8]}"):
        g("update-ref", decoy, s17)
    # Review-ref commits outside the grammar's start: a prefixed subject is no verdict and not outside;
    # one that opens with the prefix but matches the shape only later is outside, printed cut at 100.
    g("update-ref", rv(19), mk(None, {}, f"re: verdict: #19 Fix review: merge {'c' * 40}", "2026-10-05T09:40:00Z"))
    long = f"verdict: #19 Fix review: PASS, see verdict: #19 Fix review: merge {'d' * 40} for the {'x' * 20}"
    g("update-ref", rv(119), mk(None, {}, long, "2026-10-05T09:41:00Z"))
    g("update-ref", rv(219), mk(None, {}, "verdict: #19 Fix reviewer: no verdict", "2026-10-05T09:42:00Z"))
    # PR 18: merged into main under a subject holding a tab (700 lines, L>=600).
    h18 = mk(m1, {"docs/s18.md": lines(700)}, "pr 18", "2026-10-05T01:00:00Z")
    s18 = verdict(rv(18), f"verdict: #18 Fix review: merge {h18}", "18" * 16, "2026-10-05T09:45:00Z")
    # A remote ref outside review/, verdict/ and probe/: a verdict-shaped subject for 18, a cloud
    # confirmation for 18's merge, and a probe-shaped name for 17.
    g("update-ref", f"refs/remotes/origin/elsewhere/rev-17-{N17[:8]}",
      g("commit-tree", g("write-tree"), "-m",
        f"verdict: #18 Fix review: blocked {'b' * 40} harness: x\n\nbus-confirmed: cloud-18 (review/18 at {s18})"))
    # PR 20: a verdict commit authored a month before it was committed (a rebased verdict); the
    # window reads committer time.
    g("update-ref", rv(20), g("commit-tree", g("hash-object", "-t", "tree", "-w", os.devnull), "-m",
                              f"verdict: #20 Fix review: merge {'e' * 40}",
                              e={"GIT_COMMITTER_DATE": "2026-10-05T09:47:00Z", "GIT_AUTHOR_DATE": "2026-09-05T09:47:00Z"}))
    # PR 21: a class is the word up to its own colon: a block whose first word has none names no
    # class, and one whose word is followed by a second colon names the word alone.
    verdict(rv(21), f"verdict: #21 Fix review: blocked {'e' * 40} conflict also harness: x", "21" * 16,
            "2026-10-05T09:51:00Z")
    verdict(rv(21), f"verdict: #21 Fix review: blocked {'e' * 40} harness:x: y", "21" * 16, "2026-10-05T09:52:00Z")
    # PR 22: a nonce with no space after its colon, returned by a probe; PR 23: a cloud confirmation
    # with no space after its colon.
    N22 = "22" * 16
    s22 = mk(None, {"VERDICT.md": f"x\n\nbus-nonce:{N22}\n"}, f"verdict: #22 Fix review: merge {'e' * 40}",
             "2026-10-05T09:53:00Z")
    g("update-ref", rv(22), s22)
    g("update-ref", f"refs/remotes/origin/probe/rev-22-{N22[:8]}", s22)
    s23 = verdict(rv(23), f"verdict: #23 Fix review: merge {'e' * 40}", "23" * 16, "2026-10-05T09:54:00Z")
    g("update-ref", "refs/remotes/origin/verdict/23",
      g("commit-tree", g("write-tree"), "-m", f"verdict: #23\n\nbus-confirmed:cloud-23 (review/23 at {s23})"))
    tip = g("rev-parse", "main")
    # main: rows naming groups whose letters hold a 0 and a 9 at every position the group regex
    # reads, a digit inside the ranges at each (R1-555), and a group holding three dashes as the
    # real bus's do. Also a merge of 17 reached only through a side branch, 18's merge, and a
    # two-parent commit whose subject names 16's merge after a prefix.
    m10 = mk(tip, {"dev/programme/delivery/16.md": "| 16 | R1-0909 |\n",
                   "dev/programme/delivery/17.md": "| 17 | R1-9090 |\n",
                   "dev/programme/delivery/18.md": "| 18 | R10-FLOW-YIELD-PROBE |\n",
                   "dev/programme/delivery/20.md": "| 20 | R1-555 |\n"}, "rows 16 17 18 20",
             "2026-10-05T09:50:00Z")
    side1 = mk(m1, {"docs/s17.md": lines(700)}, "side", "2026-10-05T01:00:00Z")
    side = mk(f"{m1} {side1}", {"docs/s17.md": lines(700)}, "Merge pull request #17 from tvofi/fix/side",
              "2026-10-05T02:00:00Z")
    m11 = mk(f"{m10} {side}", {"docs/s17.md": lines(700)}, "Merge branch 'side'", "2026-10-05T10:00:00Z")
    m12 = mk(f"{m11} {h18}", {"docs/s18.md": lines(700)}, "Merge pull request #18 from tvofi/fix/r18\tx",
             "2026-10-05T10:10:00Z")
    y16 = mk(m1, {"docs/y16.md": lines(700)}, "y16", "2026-10-05T01:00:00Z")
    m13 = mk(f"{m12} {y16}", {"docs/y16.md": lines(700)}, 'Revert "Merge pull request #16 from tvofi/x"',
             "2026-10-05T10:20:00Z")
    g("update-ref", "refs/heads/main", m13)
    grp = lambda name, fixer: dict(group=name, issues=["i"], model=dict(fixer=fixer))
    old = json.loads(g("show", f"{r2}:{RP}"))["groups"]
    r3 = mk(r2, {RP: json.dumps(dict(groups=[*old, grp("R1-0909", "g0"), grp("R1-9090", "g9"),
                                             grp("R10-FLOW", "cut"), grp("R10-FLOW-YIELD-PROBE", "dashes"),
                                             grp("R1-555", "g5")]))},
            "roster: digit groups", "2026-10-05T13:00:00Z")
    g("update-ref", "refs/remotes/origin/roster", r3)
    vl, outside = load(R, "origin", aliases={})
    with contextlib.redirect_stdout(io.StringIO()):
        f = pr_facts(R, "main", f"refs/remotes/origin/roster:{RP}", vl, when("2026-10-06T00:00Z"))
    kind = {v["pr"]: v["reviewer"] for v in vl if v["pr"] in (16, 17, 18, 22, 23) and v["kind"] == "merge"}
    check("size: delivery rows are excluded at their '/', other dev/programme/ files count (16: 150, M<600)",
          f[16]["size"] == "M<600")
    check("product: tests/, tools/, custom_components.md and blueprints.md are not under the product prefixes (16)",
          f[16]["product"] is False)
    check("cloud: the nonce is the line-start bus-nonce, read in full hex, matched to a probe ref (16)",
          kind[16] == "cloud")
    check("cloud: no decoy marks 17 (id clou9-xcloud, a mid-line confirmation, dev-/-old/archive-other "
          "probe names, a ref outside verdict/ and probe/)", kind[17] == "local")
    check("only review/ and verdict/ refs are read: the ref outside them adds no verdict for 18 and no cloud id",
          [v["kind"] for v in vl if v["pr"] == 18] == ["merge"] and kind[18] == "local")
    check("a subject that only CONTAINS the grammar is no verdict and not outside (19)",
          all(v["pr"] != 19 for v in vl) and not any(o.startswith("re:") for o in outside))
    check("outside: the prefix 'Fix review:' exactly, and the shape matched from the start (19 twice)",
          sorted(outside) == sorted([long, "verdict: #4 Fix review: PASS\tmerge " + "a" * 40]))
    check("a verdict counts at its committer time, not its author time (20: in 10-05T09:46..09:48)",
          tally(vl, when("2026-10-05T09:46Z"), when("2026-10-05T09:48Z"), lambda v: "all")["all"]["prs"] == {20})
    check("merge walk: first-parent only; 17's side-branch merge is not its merge (17: 5 lines, S<150)",
          f[17]["size"] == "S<150")
    check("merge subject: a tab inside it leaves the parents field whole (18 merged: 700, L>=600)",
          f[18]["size"] == "L>=600")
    check("merge subject: a two-parent commit naming a PR merge after a prefix is no merge (16 stays M<600)",
          f[16]["size"] == "M<600")
    check("group regex: 0 and 9 at every position (16 R1-0909 fixer g0, 17 R1-9090 fixer g9)",
          (f[16]["fixer"], f[17]["fixer"]) == ("g0", "g9"))
    check("group regex: a digit inside the ranges at every position (20 R1-555 fixer g5)", f[20]["fixer"] == "g5")
    check("cloud: a nonce and a confirmation with no space after the colon are read (22, 23)",
          (kind[22], kind[23]) == ("cloud", "cloud"))
    check("class: the word up to its own colon, none when the first word has none (21: '' and harness)",
          sorted(v["cls"] for v in vl if v["pr"] == 21) == ["", "harness"])
    check("group regex: a group's inner dashes are part of it (18 R10-FLOW-YIELD-PROBE, not R10-FLOW)",
          f[18]["fixer"] == "dashes")
    text = io.StringIO()
    with contextlib.redirect_stdout(text):
        main(["--repo", str(R), "--tree", "main", "--window", "A=2026-10-05T00:00Z..2026-10-06T00:00Z"])
    check("main prints the bus line once and each outside subject cut at 100",
          text.getvalue().count("verdicts on the bus:") == 1 and f"  outside: {long[:100]}\n" in text.getvalue())


def _self_test_main(R: Path, d: str, tip: str, roster: str, path: str, check) -> None:
    """main() end to end over self_test's fixture: its printed rows, each stratum alone, refusals, --fetch."""
    err = io.StringIO()

    def run(*argv: str) -> tuple[int, str]:
        out = io.StringIO()
        err.truncate(0)
        err.seek(0)
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                rc = main(["--repo", d, "--tree", "main", *argv])
            except SystemExit as exc:
                rc = exc.code
        return rc, out.getvalue()

    wins = ("--window", "E=2026-09-29T00:00Z..2026-10-02T00:00Z", "--window", "L=2026-10-02T00:00Z..2026-10-06T00:00Z")
    rr = ("--roster", f"refs/remotes/origin/roster:{path}")
    rc, text = run(*wins, *(x for s in STRATA for x in ("--by", s)), "--by", "kind+origin", *rr)
    expected = (
        f"facts as of 2026-10-06T00:00Z: tree {tip[:12]} roster {roster[:12]}\n"
        "verdicts on the bus: 18; outside the grammar: 1\n"
        "  outside: verdict: #4 Fix review: PASS\tmerge aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\n"
        "taught real: harness\n"
        "taught bookkeeping: carry-missing\n"
        "untaught real: architecture-unsound, class-open, code-defect, defect, figures-false, metric-gamed, mutant-survives, mutation, "
        "mutation-survivor, mutation-untriaged, mutation-vacuous, policy-regression, product-tradeoff-regression, "
        "test-vacuous, vacuous-check, vacuous-test\n"
        "## all\n"
        "  all                      E      PRs 3 verdicts 7 real 2 (0.67/PR) book 2 (0.67/PR) incidence 2/3 (0.67) first-pass 0/3\n"
        "  all                      L      PRs 10 verdicts 11 real 3 (0.30/PR) book 0 (0.00/PR) incidence 3/10 (0.30) first-pass 7/10\n"
        "## kind\n"
        "  cloud                    E      PRs 1 verdicts 1 real 0 (0.00/PR) book 1 (1.00/PR) incidence 0/1 (0.00) first-pass 0/1\n"
        "  cloud                    L      PRs 3 verdicts 3 real 1 (0.33/PR) book 0 (0.00/PR) incidence 1/3 (0.33) first-pass 2/3\n"
        "  local                    E      PRs 3 verdicts 6 real 2 (0.67/PR) book 1 (0.33/PR) incidence 2/3 (0.67) first-pass 0/2\n"
        "  local                    L      PRs 7 verdicts 8 real 2 (0.29/PR) book 0 (0.00/PR) incidence 2/7 (0.29) first-pass 5/7\n"
        "## class\n"
        "  (merge)                  E      PRs 2 verdicts 3 real 0 (0.00/PR) book 0 (0.00/PR) incidence 0/2 (0.00) first-pass 0/0\n"
        "  (merge)                  L      PRs 7 verdicts 7 real 0 (0.00/PR) book 0 (0.00/PR) incidence 0/7 (0.00) first-pass 6/6\n"
        "  (no class)               E      PRs 1 verdicts 1 real 0 (0.00/PR) book 1 (1.00/PR) incidence 0/1 (0.00) first-pass 0/0\n"
        "  (no class)               L      PRs 0 verdicts 0 real 0 (-/PR) book 0 (-/PR) incidence 0/0 (-) first-pass 0/0\n"
        "  carry-missing            E      PRs 1 verdicts 1 real 0 (0.00/PR) book 1 (1.00/PR) incidence 0/1 (0.00) first-pass 0/1\n"
        "  carry-missing            L      PRs 0 verdicts 0 real 0 (-/PR) book 0 (-/PR) incidence 0/0 (-) first-pass 0/0\n"
        "  harness                  E      PRs 2 verdicts 2 real 2 (1.00/PR) book 0 (0.00/PR) incidence 2/2 (1.00) first-pass 0/2\n"
        "  harness                  L      PRs 3 verdicts 3 real 2 (0.67/PR) book 0 (0.00/PR) incidence 2/3 (0.67) first-pass 1/3\n"
        "  test-vacuous             E      PRs 0 verdicts 0 real 0 (-/PR) book 0 (-/PR) incidence 0/0 (-) first-pass 0/0\n"
        "  test-vacuous             L      PRs 1 verdicts 1 real 1 (1.00/PR) book 0 (0.00/PR) incidence 1/1 (1.00) first-pass 0/1\n"
        # route: PR 11's merge verdict naming a class is a merge (the class stratum keys it harness), the
        # classless block and the untaught test-vacuous route to other, which keeps its realness.
        "## route\n"
        "  (merge)                  E      PRs 2 verdicts 3 real 0 (0.00/PR) book 0 (0.00/PR) incidence 0/2 (0.00) first-pass 0/0\n"
        "  (merge)                  L      PRs 8 verdicts 8 real 0 (0.00/PR) book 0 (0.00/PR) incidence 0/8 (0.00) first-pass 7/7\n"
        "  carry-missing            E      PRs 1 verdicts 1 real 0 (0.00/PR) book 1 (1.00/PR) incidence 0/1 (0.00) first-pass 0/1\n"
        "  carry-missing            L      PRs 0 verdicts 0 real 0 (-/PR) book 0 (-/PR) incidence 0/0 (-) first-pass 0/0\n"
        "  harness                  E      PRs 2 verdicts 2 real 2 (1.00/PR) book 0 (0.00/PR) incidence 2/2 (1.00) first-pass 0/2\n"
        "  harness                  L      PRs 2 verdicts 2 real 2 (1.00/PR) book 0 (0.00/PR) incidence 2/2 (1.00) first-pass 0/2\n"
        "  other                    E      PRs 1 verdicts 1 real 0 (0.00/PR) book 1 (1.00/PR) incidence 0/1 (0.00) first-pass 0/0\n"
        "  other                    L      PRs 1 verdicts 1 real 1 (1.00/PR) book 0 (0.00/PR) incidence 1/1 (1.00) first-pass 0/1\n"
        # clause: the class rows under the row the map gives each word, and route's merge row (PR 11's
        # merge verdict naming a class is a merge here too). Class rows: harness on its step,
        # carry-missing mapped to null, the untaught test-vacuous and the classless block each on
        # their own row.
        "## clause\n"
        "  (merge)                  E      PRs 2 verdicts 3 real 0 (0.00/PR) book 0 (0.00/PR) incidence 0/2 (0.00) first-pass 0/0\n"
        "  (merge)                  L      PRs 8 verdicts 8 real 0 (0.00/PR) book 0 (0.00/PR) incidence 0/8 (0.00) first-pass 7/7\n"
        "  (no class)               E      PRs 1 verdicts 1 real 0 (0.00/PR) book 1 (1.00/PR) incidence 0/1 (0.00) first-pass 0/0\n"
        "  (no class)               L      PRs 0 verdicts 0 real 0 (-/PR) book 0 (-/PR) incidence 0/0 (-) first-pass 0/0\n"
        "  (no clause) carry-missing E      PRs 1 verdicts 1 real 0 (0.00/PR) book 1 (1.00/PR) incidence 0/1 (0.00) first-pass 0/1\n"
        "  (no clause) carry-missing L      PRs 0 verdicts 0 real 0 (-/PR) book 0 (-/PR) incidence 0/0 (-) first-pass 0/0\n"
        "  (untaught) test-vacuous  E      PRs 0 verdicts 0 real 0 (-/PR) book 0 (-/PR) incidence 0/0 (-) first-pass 0/0\n"
        "  (untaught) test-vacuous  L      PRs 1 verdicts 1 real 1 (1.00/PR) book 0 (0.00/PR) incidence 1/1 (1.00) first-pass 0/1\n"
        "  fix-review.md step 2     E      PRs 2 verdicts 2 real 2 (1.00/PR) book 0 (0.00/PR) incidence 2/2 (1.00) first-pass 0/2\n"
        "  fix-review.md step 2     L      PRs 2 verdicts 2 real 2 (1.00/PR) book 0 (0.00/PR) incidence 2/2 (1.00) first-pass 0/2\n"
        "## prior-merge\n"
        "  after-a-merge-verdict    E      PRs 2 verdicts 2 real 0 (0.00/PR) book 1 (0.50/PR) incidence 0/2 (0.00) first-pass 0/0\n"
        "  after-a-merge-verdict    L      PRs 0 verdicts 0 real 0 (-/PR) book 0 (-/PR) incidence 0/0 (-) first-pass 0/0\n"
        "  no-merge-yet             E      PRs 3 verdicts 5 real 2 (0.67/PR) book 1 (0.33/PR) incidence 2/3 (0.67) first-pass 0/3\n"
        "  no-merge-yet             L      PRs 10 verdicts 11 real 3 (0.30/PR) book 0 (0.00/PR) incidence 3/10 (0.30) first-pass 7/10\n"
        "## origin\n"
        "  finding                  E      PRs 1 verdicts 1 real 1 (1.00/PR) book 0 (0.00/PR) incidence 1/1 (1.00) first-pass 0/1\n"
        "  finding                  L      PRs 1 verdicts 1 real 0 (0.00/PR) book 0 (0.00/PR) incidence 0/1 (0.00) first-pass 1/1\n"
        "  group                    E      PRs 0 verdicts 0 real 0 (-/PR) book 0 (-/PR) incidence 0/0 (-) first-pass 0/0\n"
        "  group                    L      PRs 3 verdicts 4 real 1 (0.33/PR) book 0 (0.00/PR) incidence 1/3 (0.33) first-pass 2/3\n"
        "  none                     E      PRs 2 verdicts 6 real 1 (0.50/PR) book 2 (1.00/PR) incidence 1/2 (0.50) first-pass 0/2\n"
        "  none                     L      PRs 6 verdicts 6 real 2 (0.33/PR) book 0 (0.00/PR) incidence 2/6 (0.33) first-pass 4/6\n"
        "## size\n"
        "  ?                        E      PRs 3 verdicts 7 real 2 (0.67/PR) book 2 (0.67/PR) incidence 2/3 (0.67) first-pass 0/3\n"
        "  ?                        L      PRs 2 verdicts 2 real 1 (0.50/PR) book 0 (0.00/PR) incidence 1/2 (0.50) first-pass 1/2\n"
        "  L>=600                   E      PRs 0 verdicts 0 real 0 (-/PR) book 0 (-/PR) incidence 0/0 (-) first-pass 0/0\n"
        "  L>=600                   L      PRs 2 verdicts 2 real 0 (0.00/PR) book 0 (0.00/PR) incidence 0/2 (0.00) first-pass 2/2\n"
        "  M<600                    E      PRs 0 verdicts 0 real 0 (-/PR) book 0 (-/PR) incidence 0/0 (-) first-pass 0/0\n"
        "  M<600                    L      PRs 3 verdicts 3 real 0 (0.00/PR) book 0 (0.00/PR) incidence 0/3 (0.00) first-pass 3/3\n"
        "  S<150                    E      PRs 0 verdicts 0 real 0 (-/PR) book 0 (-/PR) incidence 0/0 (-) first-pass 0/0\n"
        "  S<150                    L      PRs 3 verdicts 4 real 2 (0.67/PR) book 0 (0.00/PR) incidence 2/3 (0.67) first-pass 1/3\n"
        "## product\n"
        "  False                    E      PRs 3 verdicts 7 real 2 (0.67/PR) book 2 (0.67/PR) incidence 2/3 (0.67) first-pass 0/3\n"
        "  False                    L      PRs 7 verdicts 7 real 2 (0.29/PR) book 0 (0.00/PR) incidence 2/7 (0.29) first-pass 5/7\n"
        "  True                     E      PRs 0 verdicts 0 real 0 (-/PR) book 0 (-/PR) incidence 0/0 (-) first-pass 0/0\n"
        "  True                     L      PRs 3 verdicts 4 real 1 (0.33/PR) book 0 (0.00/PR) incidence 1/3 (0.33) first-pass 2/3\n"
        "## fixer\n"
        "  gpt                      E      PRs 0 verdicts 0 real 0 (-/PR) book 0 (-/PR) incidence 0/0 (-) first-pass 0/0\n"
        "  gpt                      L      PRs 1 verdicts 1 real 0 (0.00/PR) book 0 (0.00/PR) incidence 0/1 (0.00) first-pass 1/1\n"
        "  haiku                    E      PRs 0 verdicts 0 real 0 (-/PR) book 0 (-/PR) incidence 0/0 (-) first-pass 0/0\n"
        "  haiku                    L      PRs 1 verdicts 1 real 0 (0.00/PR) book 0 (0.00/PR) incidence 0/1 (0.00) first-pass 1/1\n"
        "  none                     E      PRs 2 verdicts 6 real 1 (0.50/PR) book 2 (1.00/PR) incidence 1/2 (0.50) first-pass 0/2\n"
        "  none                     L      PRs 6 verdicts 6 real 2 (0.33/PR) book 0 (0.00/PR) incidence 2/6 (0.33) first-pass 4/6\n"
        "  opus                     E      PRs 1 verdicts 1 real 1 (1.00/PR) book 0 (0.00/PR) incidence 1/1 (1.00) first-pass 0/1\n"
        "  opus                     L      PRs 1 verdicts 1 real 0 (0.00/PR) book 0 (0.00/PR) incidence 0/1 (0.00) first-pass 1/1\n"
        "  sonnet                   E      PRs 0 verdicts 0 real 0 (-/PR) book 0 (-/PR) incidence 0/0 (-) first-pass 0/0\n"
        "  sonnet                   L      PRs 1 verdicts 2 real 1 (1.00/PR) book 0 (0.00/PR) incidence 1/1 (1.00) first-pass 0/1\n"
        "## kind+origin\n"
        "  cloud+finding            E      PRs 0 verdicts 0 real 0 (-/PR) book 0 (-/PR) incidence 0/0 (-) first-pass 0/0\n"
        "  cloud+finding            L      PRs 1 verdicts 1 real 0 (0.00/PR) book 0 (0.00/PR) incidence 0/1 (0.00) first-pass 1/1\n"
        "  cloud+none               E      PRs 1 verdicts 1 real 0 (0.00/PR) book 1 (1.00/PR) incidence 0/1 (0.00) first-pass 0/1\n"
        "  cloud+none               L      PRs 2 verdicts 2 real 1 (0.50/PR) book 0 (0.00/PR) incidence 1/2 (0.50) first-pass 1/2\n"
        "  local+finding            E      PRs 1 verdicts 1 real 1 (1.00/PR) book 0 (0.00/PR) incidence 1/1 (1.00) first-pass 0/1\n"
        "  local+finding            L      PRs 0 verdicts 0 real 0 (-/PR) book 0 (-/PR) incidence 0/0 (-) first-pass 0/0\n"
        "  local+group              E      PRs 0 verdicts 0 real 0 (-/PR) book 0 (-/PR) incidence 0/0 (-) first-pass 0/0\n"
        "  local+group              L      PRs 3 verdicts 4 real 1 (0.33/PR) book 0 (0.00/PR) incidence 1/3 (0.33) first-pass 2/3\n"
        "  local+none               E      PRs 2 verdicts 5 real 1 (0.50/PR) book 1 (0.50/PR) incidence 1/2 (0.50) first-pass 0/1\n"
        "  local+none               L      PRs 4 verdicts 4 real 1 (0.25/PR) book 0 (0.00/PR) incidence 1/4 (0.25) first-pass 3/4\n"
    )
    check("main: every row of the bundle over the fixture, as printed (hand-derived from the fixture's verdicts)",
          rc == 0 and text == expected)
    sections = dict(x.split("\n", 1) for x in text.split("## ")[1:])
    for s in STRATA:
        rc1, alone = run(*wins, "--by", s, *rr)
        check(f"main --by {s} alone prints the same {s} rows", rc1 == 0 and alone.split(f"## {s}\n")[-1] == sections[s])
    rc, text = run(*wins, "--real-extra", "zeta,carry-missing,omega,beta,kappa,delta")
    check("main --real-extra names the words, sorted, and moves PR 2's block to real (E: real 3, book 1)",
          text.startswith("REAL = the study's list + beta, carry-missing, delta, kappa, omega, zeta\n") and " E      PRs 3 verdicts 7 real 3 " in text
          and "book 1 (0.33/PR)" in text)
    check("main: a class set left empty prints '-' (carry-missing judged real leaves no taught bookkeeping word)",
          "\ntaught bookkeeping: -\n" in text)
    rc, text = run(*wins, "--by", "size", "--as-of", "2026-10-04T00:00Z")
    check("main --as-of takes the facts at T, not at the latest until; a PR first reviewed after T is its own row",
          text.startswith("facts as of 2026-10-04T00:00Z: ")
          and "  (unreviewed at T)        L      PRs 6 verdicts 6 real 1 " in text)
    rc, text = run(*wins, "--window", "A=2026-10-03T00:00Z..2026-10-05T00:00Z", "--by", "size")
    check("main: the facts default to the LATEST until of any window, not the last named's (A, 10-05)",
          text.startswith("facts as of 2026-10-06T00:00Z: "))
    check("main: no fact stratum asked, no facts taken (the bus line comes first)",
          run(*wins, "--by", "kind")[1].startswith("verdicts on the bus: "))
    for why, argv in (("no window", ()), ("an unknown stratum", (*wins, "--by", "nope")),
                      ("origin without --roster", (*wins, "--by", "kind+origin")),
                      ("fixer without --roster", (*wins, "--by", "fixer"))):
        check(f"main refuses {why} (exit 2)", run(*argv)[0] == 2)
    run(*wins, "--by", "nope+aa+zz+mm+bb+kk")
    check("main names the unknown strata sorted",
          "unknown stratum ['aa', 'bb', 'kk', 'mm', 'nope', 'zz']" in err.getvalue())
    run(*wins, "--by", "nope+origin")
    check("main: an unknown stratum is refused before a missing --roster", "unknown stratum ['nope']" in err.getvalue())
    # --fetch reads the remote's refs/heads/{review,probe,verdict}/* into refs/remotes/<remote>/*/*, by
    # its own refspecs (the remote carries no configured fetch refspec), forced, with every tag.
    from throwaway_git import throwaway_git_env, throwaway_git_init
    env = throwaway_git_env()
    g = lambda *x, at=d: subprocess.run(["git", "-C", at, *x], capture_output=True, text=True, check=True,
                                        env=env).stdout.strip()
    up = os.path.join(d, ".git", "upstream.git")
    throwaway_git_init(up, "-q", "--bare")
    g("config", "remote.origin.url", up)
    s13, s12 = g("rev-parse", "refs/remotes/origin/review/13"), g("rev-parse", "refs/remotes/origin/review/12")
    s5, nonce = g("rev-parse", "refs/remotes/origin/review/5"), NONCE_RE.search(g("show", f"{s13}:VERDICT.md"))[1]
    vc = g("commit-tree", g("rev-parse", f"{s12}^{{tree}}"), "-m",
           f"verdict: #12\n\nbus-confirmed: cloud-12 (review/12 at {s12})")
    g("push", "-q", up, f"{s13}:refs/heads/review/15", f"{s12}:refs/heads/review/12",
      f"{s13}:refs/heads/probe/rev-13-{nonce[:8]}", f"{vc}:refs/heads/verdict/12")
    # The tag names a commit only the remote holds, so no history fetched carries it: only --tags brings it.
    only = g("commit-tree", g("hash-object", "-t", "tree", "-w", os.devnull, at=up), "-m", "remote only", at=up)
    g("update-ref", f"refs/tags/archive/probe/rev-5-{NONCE_RE.search(g('show', f'{s5}:VERDICT.md'))[1][:8]}",
      only, at=up)
    g("update-ref", "-d", "refs/remotes/origin/review/13")
    # review/12 locally points at 13's verdict, which its remote tip does not descend from: only a forced
    # fetch moves it back.
    g("update-ref", "refs/remotes/origin/review/12", s13)
    check("main --fetch refuses a missing window, an unknown stratum and a missing --roster before it fetches",
          run("--fetch")[0] == 2 and run(*wins, "--fetch", "--by", "nope")[0] == 2
          and run(*wins, "--fetch", "--by", "origin")[0] == 2
          and not g("for-each-ref", "refs/remotes/origin/review/15"))
    before = run(*wins, "--by", "kind")[1]
    after = run(*wins, "--by", "kind", "--fetch")[1]
    check("main --fetch reads the remote's review, probe and verdict refs and its tags (13 back; 12, 13 and 5 now cloud)",
          "verdicts on the bus: 17;" in before and "verdicts on the bus: 18;" in after
          and "  cloud                    L      PRs 3 " in before and "  cloud                    L      PRs 6 " in after)


def _self_test_guardrail(R: Path, verdict, check) -> None:
    """The guardrail's calibration: a planted miss of each real class trips its arm, and a null window does not."""
    H = "c" * 40
    words = sorted(REAL_CATCH | REAL_EXTRA)
    study = (ROOT / "dev/audit/rounds/round10/D13/yield-probe.md").read_text()
    nine = re.search(r"Nine block words outside it[^:]*:\n\n((?:- .*\n)+)", study)
    check("REAL_EXTRA is the study record's nine words outside the list, word for word",
          nine is not None and set(re.findall(r"^- (\S+)", nine[1], re.M)) == set(REAL_EXTRA) and len(REAL_EXTRA) == 9)
    # One PR per word, each blocked under it in a real subject, so realness is load's rule, not this test's.
    for i, w in enumerate([*words, "carry-missing", "typo-word", "zz-word"]):
        verdict(f"refs/remotes/origin/review/{200 + i}", f"verdict: #{200 + i} Fix review: blocked {H} {w}: x",
                f"{200 + i:08x}" + "c" * 24, f"2026-11-01T00:{i:02d}:00Z")
    # Carry dr-13: explicit aliases= keeps temp-repo tests decoupled from ROOT's wave script;
    # dr-7: REAL_EXTRA keeps 'tests-red' and _self_test_guardrail keys on raw_cls so it does not KeyError.
    bus = load(R, "origin", REAL_CATCH | REAL_EXTRA, aliases={"tests-red": "ci-red", "merge-conflict": "conflict"})[0]
    real = {v["raw_cls"]: v["real"] for v in bus if v["pr"] >= 200}
    check("dr-7/dr-13: tests-red folds cls to ci-red while raw_cls stays tests-red and real stays True",
          any(v["raw_cls"] == "tests-red" and v["cls"] == "ci-red" and v["real"] for v in bus if v["pr"] >= 200))
    check("policy_lint --verdict-aliases emits all 24 canonical keys including required-red and round-12 aliases",
          len(verdict_aliases()) == 24 and verdict_aliases().get("required-red") == "ci-red"
          and verdict_aliases().get("tests-red") == "ci-red"
          and verdict_aliases().get("merge-conflict") == "conflict"
          and verdict_aliases().get("test-gap") == "mutation-vacuous"
          and verdict_aliases().get("correctness") == "code-defect"
          and verdict_aliases().get("double-fix") == "code-defect"
          and verdict_aliases().get("stress-unmeasured") == "ungated"
          and verdict_aliases().get("record-content") == "contract")
    check("load reads every guardrail word real, a taught bookkeeping word and an untaught one not",
          all(real[w] for w in words) and not any(real[w] for w in ("carry-missing", "typo-word", "zz-word")))
    t0 = when("2026-12-01T00:00Z")
    end = when("2027-01-01T00:00Z")

    def win(n: int, k: int, cls: str, who: str = "cloud", pr0: int = 1000) -> list[dict]:
        return [dict(pr=pr0 + i, t=t0 + timedelta(minutes=pr0 - 1000 + i), kind="blocked" if i < k else "merge",
                     cls=cls if i < k else "", real=i < k and real[cls], reviewer=who) for i in range(n)]

    trip = lambda line: line.endswith("would-trip: audit the last reviews with a planted defect (report-only)")
    check("a planted miss of each class trips: 4/30 trips the all arm (P = 0.0495), 5/30 does not (0.1161)",
          all(trip(guardrail(win(30, 4, w), end, 30, P0)) and guardrail(win(30, 5, w), end, 30, P0).endswith(
              "= 0.1161 -> ok (report-only)") for w in words))
    check("the seat-family arm at the carry's point: 2/20 is ok (P = 0.0526 > ALPHA), 1/20 trips (0.0123)",
          all(guardrail(win(20, 2, w), end, 20, P0, "cloud").endswith("= 0.0526 -> ok (report-only)")
              and trip(guardrail(win(20, 1, w), end, 20, P0, "cloud")) for w in words))
    check("the all arm prints its span, incidence and four-decimal P",
          guardrail(win(30, 4, "harness"), end, 30, P0)
          == "GUARDRAIL all last 30 PRs (first verdict 12-01T00:00Z..12-01T00:29Z): incidence 4/30; "
             "P(X<=4|30,0.28) = 0.0495 -> would-trip: audit the last reviews with a planted defect (report-only)")
    check("blocks under a bookkeeping or an unclassified word catch nothing: 30/30 of them trip at 0/30",
          all(" incidence 0/30;" in guardrail(win(30, 30, w), end, 30, P0) and trip(guardrail(win(30, 30, w), end, 30, P0))
              for w in ("carry-missing", "typo-word")))
    check("a null window at the baseline (8/30, 6/20) trips no arm",
          not trip(guardrail(win(30, 8, "harness"), end, 30, P0))
          and not trip(guardrail(win(20, 6, "defect", "local"), end, 20, P0, "local")))
    check("fewer PRs than N is insufficient, never a trip",
          guardrail(win(29, 0, "harness"), end, 30, P0) == "GUARDRAIL all insufficient: 29 reviewed PRs < N=30")
    mixed = win(20, 6, "harness", "cloud") + win(20, 1, "harness", "local", 2000)
    check("each family arm reads only its own seats: cloud 6/20 ok, local 1/20 trips, the all arm the last 30",
          not trip(guardrail(mixed, end, 20, P0, "cloud")) and trip(guardrail(mixed, end, 20, P0, "local"))
          and " incidence 1/20;" in guardrail(mixed, end, 20, P0, "local")
          and " incidence 1/30;" in guardrail(mixed, end, 30, P0))
    by_model = [dict(v, model="opus") for v in win(20, 1, "harness", "cloud")] + win(20, 6, "harness", "cloud", 2000)
    check("a model arm reads only the verdicts that model gave: opus 1/20 trips, the cloud arm 6/20 does not",
          trip(guardrail(by_model, end, 20, P0, "model:opus")) and " incidence 1/20;" in guardrail(by_model, end, 20, P0, "model:opus")
          and guardrail(by_model, end, 20, P0, "model:opus").startswith("GUARDRAIL model:opus last 20 PRs")
          and not trip(guardrail(by_model, end, 20, P0, "cloud")))
    tie = [dict(win(1, 1, "harness")[0], pr=5000), dict(win(1, 0, "harness")[0], pr=5001)]
    check("a PR's own later catch counts, one at until does not; the latest N by first verdict, ties on PR number",
          " incidence 0/20;" in guardrail([*win(20, 0, "harness"), dict(win(1, 1, "harness")[0], t=end)], end, 20, P0)
          and " incidence 2/20;" in guardrail([*win(20, 1, "harness"), dict(win(2, 2, "harness")[1], t=end - timedelta(minutes=1))],
                                              end, 20, P0)
          and " incidence 0/1;" in guardrail(tie, end, 1, P0) and " incidence 0/1;" in guardrail(tie[::-1], end, 1, P0))
    late = [dict(win(1, 1, "harness")[0], pr=9001, t=t0 + timedelta(hours=2)), dict(win(1, 0, "harness")[0], pr=9002, t=t0 + timedelta(hours=1)),
            dict(win(1, 0, "harness")[0], pr=9001, t=t0 + timedelta(hours=3))]
    check("the latest N by FIRST verdict, not PR number and not a PR's later re-review (9002 before 9001)",
          guardrail(late, end, 1, P0).startswith("GUARDRAIL all last 1 PRs (first verdict 12-01T02:00Z..12-01T02:00Z): incidence 1/1;")
          and guardrail(late[1:], end, 1, P0).startswith("GUARDRAIL all last 1 PRs (first verdict 12-01T03:00Z"))
    odd = [dict(win(1, 1, "harness")[0], cls=w, real=False) for w in "hgfedcba"]
    check("unclassified: a blocked word neither real nor taught, once and sorted; a merge's word, a taught one "
          "and one at until are not",
          unclassified(bus + [dict(win(1, 0, "harness")[0], cls="merge-word"), dict(odd[0], cls="at-until", t=end)], end,
                       ("carry-missing",)) == ["typo-word", "zz-word"]
          and unclassified(odd, end, ()) == list("abcdefgh"))
    out = io.StringIO()
    argv = ["--repo", str(R), "--tree", "main", "--window", "F=2026-09-01T00:00Z..2026-10-02T00:00Z", "--guardrail"]
    with contextlib.redirect_stdout(out):
        rc = main([*argv, "--window", "G=2026-11-01T00:00Z..2026-11-02T00:00Z"])
    text = out.getvalue()
    check("main --guardrail counts the extended list and closes its output with one line per arm and the unclassified words",
          rc == 0 and "REAL = the study's list + " + ", ".join(sorted(REAL_EXTRA)) in text
          and text.splitlines()[-5:] == [
              "GUARDRAIL all last 30 PRs (first verdict 10-05T09:54Z..11-01T00:28Z): incidence 26/30; "
              "P(X<=26|30,0.28) = 1.0000 -> ok (report-only)",
              "GUARDRAIL cloud insufficient: 11 reviewed PRs < N=20",
              "GUARDRAIL local last 20 PRs (first verdict 11-01T00:09Z..11-01T00:28Z): incidence 17/20; "
              "P(X<=17|20,0.28) = 1.0000 -> ok (report-only)",
              "GUARDRAIL model:opus insufficient: 1 reviewed PRs < N=20",
              "GUARDRAIL unclassified block words (neither real nor taught): typo-word, zz-word"])
    with contextlib.redirect_stdout(io.StringIO()) as early:
        main(argv)
    check("main --guardrail cuts at the latest window's until, and prints '-' with no unclassified word",
          early.getvalue().splitlines()[-1] == "GUARDRAIL unclassified block words (neither real nor taught): -"
          and "GUARDRAIL all insufficient: " in early.getvalue())

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
