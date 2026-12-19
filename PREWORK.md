STATUS: READY

Issue: #4595 (D11-k1-3, D11-k3-1, D11-k1-1)
Base SHA (origin/main at branch cut, unchanged at re-measure): 346ae68de9e2cdf7ddaffe199717bb5b7afb1b34
Head SHA (code, measured): 8f387a1a8a01e4792f63a4841ccf306081925aa3. Every later
commit (837352eaf5, d3f3967004, the merge, this rewrite) touches only PREWORK.md.
Measured at: 2026-12-19, origin/main tip 346ae68de9

## Ruling applied, and where it comes from

The previous PREWORK.md was BLOCKED on owner choice (a), (b) or (c) for
`tests/entities.py` and `tests/features.py`, the two budget graders rule H derives
and no CODEOWNERS line holds. Ruling (owner delegated decisions to the sweep's
recommendation, 2026-12-19): (c), accept both as a stated residue of rule H, named
with the reason in H's docstring; no CODEOWNERS line for them.

Provenance. The ruling is quoted from the stored prompt of the owner's scheduled
routine `r12prework-4595-r2` (trigger trig_01FjmrsJfUFZCMoQJTy7sQ1A, fired
2026-12-19T21:04Z), which dispatched this resume seat. It is not yet in
`dev/programme/RULINGS.md` or on issue #4595. The concurrent seat on this branch
could not read it, so d3f3967004 recorded 8f387a1a8a as `pending owner
confirmation`. That was correct from where that seat stood. This rewrite supersedes
it by naming the source. The round-12 fixer should have the orchestrator record the
ruling in RULINGS.md, verbatim and dated, or quote it in the PR body. The owner's
approving review of the PR confirms it either way, because the CODEOWNERS change
below already requires that review.

Applied in 8f387a1a8a (`dev/audit/rounds/round6/D11/fix/codeowners_gap.py`):

- H's docstring names the residue and its reason: both quote cap files, they are the
  suite's two largest scripts, owning them changes what a seat must do, and no
  syntactic shape narrows H to exclude them.
- `H_RESIDUE = ("tests/entities.py", "tests/features.py")` and `h_residue()`. H does
  not demand an owner for a residue entry. Any other group the file is in still
  grades it: `tests/features.py` is also in B (exec'd by a workflow), so it stays
  covered only by a pin or an owner. At the head it is tagged NO-PR-JOB.
- The run prints `#   RESIDUE <path>` per applied entry, and `RESULT h_residue_files`
  and `RESULT stale_residue_entries`. `--check` refuses a stale entry: one H no longer
  derives, or one an owner now holds. So the list cannot outlast its reason. A later
  CODEOWNERS line for either file must drop it from `H_RESIDUE` in the same PR.
- `--self-test` gains 3 RESIDUE rows: one applied entry, and two nulls (not derived,
  owner-held).

A residue list is the hand-kept exclusion shape the earlier PREWORK.md called refused
by fixer.md step 8. It is here only under the owner's ruling (c), and the staleness
refusal bounds it.

## Policy-file change on the branch (merges only on the owner's approving review)

`.github/CODEOWNERS` (commit 71685ec7c8) is a policy-file change, left as made:
- It drops the ownerless `/tools/audit/briefs/` COMMON.md line, the ownerless
  `/dev/governance/roles/COMMON.md` line, and the comment calling COMMON.md
  not policy.
- It owns `/tests/structure.py` and `/tests/cycle_lane.py`.

It merges only on the owner's approving GitHub review (code-owner rule of
`main-protect-checks`). This branch adds no further policy edit. It edits no
`*_budgets.json` and raises no budget.

Still owed a look, not touched: `dev/governance/decisions/0008-a-seat-identity-distinct-from-the-owner.md:58`
repeats the stale "COMMON.md is not policy" rationale. A decision is a record, so
whether to annotate it is the orchestrator's call.

## Harness, before (base 346ae68de9) and after (head 8f387a1a8a)

The harnesses come from r12pre/find/D11-k3 (harnesses/AE/harness/) and r12pre/find/D11-k1
(harness/). The sha1 values were checked this run. Each was run from the tree root
with PYTHONPATH=tests/hastub. The base was run in a detached worktree.

| harness (sha1) | base | head |
|---|---|---|
| policy_owner_gap.py (a7cd02d89abe…) | policy_files=54, unowned_policy_files=1 (dev/governance/roles/COMMON.md) | policy_files=54, unowned_policy_files=0 |
| policy_owner_gap.py over CODEOWNERS.null (554dae1c3e4e…), null control | — | unowned_policy_files=11 (the matcher reads ownership) |
| G2_3.py (e75683561ba1…) | policy files: 86, unowned_policy_files=1 (COMMON.md) | unowned_policy_files=0 |
| G1_1.sh (edf87f73b498…) | grader_edit_owner_gated=0 | grader_edit_owner_gated=1; owner structure.py 1, cycle_lane.py 1, entities.py 0 (the stated residue) |
| G1_1.sh control arms (both ends) | budget_file_raise_refused_by_brg=1, grader_loosening_refused_by_brg=0, structure_py_green_grow_plus_clamp=1, grow_only=0 | same |

The tree's own rule (`python3 -I <codeowners_gap.py> --check`), code × CODEOWNERS:

| code | CODEOWNERS | exit | result |
|---|---|---|---|
| head | base | 1 | UNCOVERED COMMON.md, cycle_lane.py, structure.py; RESIDUE entities.py, features.py (the failing test) |
| base | base | 0 | uncovered_files=0 (the gap the existing check cannot see, which is the finding) |
| head | head | **0** | uncovered_files=0, h_residue_files=2, stale_residue_entries=0 |
| base | head | 0 | uncovered_files=0 (what CI's pinned step runs on this PR) |

The head-over-head surface has 322 files: 20 workflows, 204 exec'd, 28 imported, 5 run
by path, 5 hooks, 1 settings, 58 policy, and 6 graders derived (4 demanded, 2 residue).
features.py counts once, through B.

## PROOF (hand mutants; `mutant_run.py` draws no LINE_REVERT here, because dev/ is outside its draw)

The killing check K passes only if all three hold:
- `--self-test` exits 0.
- `--check` over the head CODEOWNERS exits 0, prints no UNCOVERED, prints RESIDUE for
  exactly {entities.py, features.py}, and tags features.py NO-PR-JOB, PINNED or COVERED.
- `--check` over the base CODEOWNERS prints UNCOVERED for exactly {COMMON.md,
  cycle_lane.py, structure.py}.

Unmutated: PASS.

PROOF: 13/13 KILLED. The driver is in the appendix (sha1 bc2ae02522b2…):

| mutant | how K killed it |
|---|---|
| M1 CODEOWNERS: COMMON.md un-owned again | head uncovered COMMON.md |
| M2 CODEOWNERS: structure.py line dropped | head uncovered structure.py |
| M3 G and H dropped from the surface | base uncovered set wrong |
| M4 G and H pinnable | base uncovered set wrong |
| M5 comment lines read as code | self-test red |
| M6 policy corpus not located | base loses COMMON.md |
| M7 commented run.sh lines counted | self-test red |
| M8 residue never stale | self-test red |
| M9 residue entry need not be derived by H | self-test red |
| M10 residue ignores an owner | self-test red |
| M11 residue drops the file from every group | features.py left B |
| M12 residue emptied | head uncovered entities.py, features.py |
| M13 residue widened to every grader | self-test red |

## Tests run

These ran at the head, in a scratch commit with PREWORK.md removed, which is the PR's
real diff, unless a line says otherwise:

- `closure.py select --diff $(git merge-base origin/main HEAD)`: MODE: SCOPED -- 2
  script(s) run (tests/entities.py, tests/harness_headers.py), 41 scoped out.
  With PREWORK.md present it is MODE: FULL, because no closure mentions it.
- tests/entities.py: ALL 3238 ENTITY CHECKS PASSED (exit 0).
- tests/harness_headers.py: ALL 112 HARNESS HEADER CHECKS PASSED.
- tests/structure.py: STRUCTURE RATCHET PASSED.
- codeowners_gap.py --self-test: 59 probe(s), 20 null(s), 0 wrong, with the GRADER,
  OWNER and RESIDUE rows all ok.
- node tools/policy/field_coverage.mjs: FIELD COVERAGE ok.
- node tools/policy/policy_lint.mjs: FIXTURE ok. node tools/policy/rules_sync.mjs --check: ok.
- tests/layout.py --guard: 0 refusals. With PREWORK.md present it gives 3 refusals,
  all in PREWORK.md's old text: placement, and two citations of retired paths.
- tools/pr/ci_predict.py --base origin/main: "no closures, fast, governance or
  instrument red predicted against 346ae68de9e2 (a data-file read is not seen)". The
  field-coverage BOOTSTRAP red that the earlier PREWORK.md expected is not predicted.
  ci_predict does not model the base's pinned field_coverage.mjs reading the
  `pinned tests/structure.py` row as DEAD, so that risk stands until CI shows
  otherwise. If it goes red, answer by fixer.md step 5: split into p1/p2, or register
  the row in unpinned data.
- Pre-existing, not introduced here: a SyntaxWarning for `"\;"` in the PROBES table
  (the `find -exec` row). It is present at base.

## What the round-12 fixer must still do to open the PR

0. Get ruling (c) recorded (see Provenance above). If the owner rejects it, revert
   8f387a1a8a, apply (a) or (b), and re-run the mutants, the harnesses and the gate.
1. Delete PREWORK.md. It is an unclassified tracked file, and it forces FULL and
   trips the layout guard.
2. Land the appendix driver as a harness under dev/audit/harnesses/ (fixer.md step 18),
   classify it (closure or `INERT`, `ci_predict.py --apply-inert`), and give it its
   harness header.
3. Run `prepr.sh` scoped. Write the body (`Closes #4595`). State the ruling (c)
   residue and that the CODEOWNERS change needs the owner's approving review. Push via
   `app_push.sh`.
4. Re-run steps 2–8 of fixer.md if main has moved since 346ae68de9.
5. No root-cause seat is triggered: no released defect.

## Appendix: mutant driver (run from the tree root at the head: `python3 -I mutants.py <copy of base CODEOWNERS>`)

```python
#!/usr/bin/env python3
"""Hand-mutant driver for #4595's codeowners_gap rule G/H and H's residue.
Run from the tree root at the head: python3 -I <this> <base-CODEOWNERS-copy>.
K (the killing check): --self-test exits 0; --check over the head CODEOWNERS
exits 0, prints RESIDUE exactly {entities.py, features.py}, no UNCOVERED, and
tags features.py NO-PR-JOB/PINNED/COVERED in the surface; over the base
CODEOWNERS prints UNCOVERED exactly {COMMON.md, cycle_lane.py, structure.py}."""
import re, subprocess, sys, shutil
F = "dev/audit/rounds/round6/D11/fix/codeowners_gap.py"; CO = ".github/CODEOWNERS"
BASE_CO = open(sys.argv[1]).read()
HEAD_SRC, HEAD_CO = open(F).read(), open(CO).read()
def gap(arg):
    p = subprocess.run(["python3", "-I", F, arg], capture_output=True, text=True)
    return p.returncode, p.stdout
def tags(out, tag):
    return {m.group(1) for m in re.finditer(rf"^#   {tag} (\S+)", out, re.M)}
def K():
    e, _ = gap("--self-test")
    if e: return "self-test red"
    open(CO, "w").write(HEAD_CO if CUR_CO is None else CUR_CO)
    e, out = gap("--check")
    if e or tags(out, "UNCOVERED") or tags(out, "RESIDUE") != {"tests/entities.py", "tests/features.py"}:
        return f"head: exit {e} uncovered {sorted(tags(out,'UNCOVERED'))} residue {sorted(tags(out,'RESIDUE'))}"
    if not any("tests/features.py" in tags(out, t) for t in ("NO-PR-JOB", "PINNED", "COVERED")):
        return "head: features.py left its other group"
    open(CO, "w").write(BASE_CO)
    e, out = gap("--check")
    want = {"dev/governance/roles/COMMON.md", "tests/cycle_lane.py", "tests/structure.py"}
    if tags(out, "UNCOVERED") != want:
        return f"base: uncovered {sorted(tags(out,'UNCOVERED'))}"
    return None
def src(a, b, n=1):
    assert a in HEAD_SRC, a
    return HEAD_SRC.replace(a, b, n)
M = [
 ("M1 CODEOWNERS: COMMON.md un-owned again", None, HEAD_CO.replace("/dev/governance/dimensions/", "/dev/governance/roles/COMMON.md\n/dev/governance/dimensions/", 1)),
 ("M2 CODEOWNERS: structure.py line dropped", None, HEAD_CO.replace("/tests/structure.py                       @tvofi\n", "")),
 ("M3 G and H dropped from the surface", src('+ s["policy"] + demanded))', '))'), None),
 ("M4 G and H pinnable", src('owner_only = set(s["policy"]) | set(demanded)', 'owner_only = set()'), None),
 ("M5 comment lines read as code", src('        if ln.lstrip().startswith(("#", "//", "*")):\n            continue\n', ''), None),
 ("M6 policy corpus not located", src('(p := locate(n)) in have', '(p := n) in have'), None),
 ("M7 commented run.sh lines counted", src('for ln in run_text.splitlines() if not ln.lstrip().startswith("#")', 'for ln in run_text.splitlines()'), None),
 ("M8 residue never stale (staleness dropped)", src('return applied, [f for f in residue if f not in applied]', 'return applied, []'), None),
 ("M9 residue entry need not be derived by H", src('applied = [f for f in residue if f in graders and not covered([f], rules)]', 'applied = [f for f in residue if not covered([f], rules)]'), None),
 ("M10 residue ignores an owner", src('applied = [f for f in residue if f in graders and not covered([f], rules)]', 'applied = [f for f in residue if f in graders]'), None),
 ("M11 residue drops the file from every group", src('files = sorted(set(s["workflows"] + s["execs"]', 'files = sorted(set(f for f in s["workflows"] + s["execs"]').replace('+ s["policy"] + demanded))', '+ s["policy"] + demanded if f not in residue))', 1), None),
 ("M12 residue emptied", src('H_RESIDUE = ("tests/entities.py", "tests/features.py")', 'H_RESIDUE = ()'), None),
 ("M13 residue widened to every grader", src('applied = [f for f in residue if f in graders and not covered([f], rules)]', 'applied = [f for f in graders if not covered([f], rules)]'), None),
]
CUR_CO = None
try:
    r = K(); print("UNMUTATED:", "PASS" if r is None else "FAIL " + r)
    killed = 0
    for name, s, co in M:
        open(F, "w").write(s or HEAD_SRC); CUR_CO = co
        r = K(); killed += r is not None
        print(f"{name}: {'KILLED (' + r + ')' if r else 'SURVIVED'}")
        CUR_CO = None
    print(f"PROOF: {killed}/{len(M)} KILLED")
finally:
    open(F, "w").write(HEAD_SRC); open(CO, "w").write(HEAD_CO)
```
