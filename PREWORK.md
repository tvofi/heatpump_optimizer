STATUS: BLOCKED owner ruling owed on owning tests/entities.py and tests/features.py (budget-grader surface H); codeowners_gap.py --check refuses the head until it lands

Issue: #4595 (D11-k1-3, D11-k3-1, D11-k1-1)
Base SHA (origin/main at branch cut): 346ae68de9e2cdf7ddaffe199717bb5b7afb1b34
Head SHA (code, measured): e1104aa9f1f205e1dd8e833a9f7ff6473efac647 — PREWORK.md is the only later commit
(the harness, mutant and check figures were taken at fde864d786; e1104aa9f1 only restores
one field_coverage.mjs string to its origin/main text, see below)
Measured at: 2026-12-19T20:53Z, origin/main tip 346ae68de9

## What the branch does

- `dev/audit/rounds/round6/D11/fix/codeowners_gap.py`: two must-own surface groups,
  never pinnable (a restore cannot hold for a file the `tests / fast` job runs from
  the PR's copy, nor is a policy file graded by a job):
  - G, the policy corpus: `policy_lint.mjs`'s exported `policyFiles()`, each through
    `tests/layout.py` `locate`. One owner for "what is policy", no second list.
  - H, budget graders: a tracked script a non-comment line of `tests/run.sh` names
    by path whose code (comments and docstrings blanked) quotes the basename of a
    tracked `*_budgets.json`. Over-approximates, as group F does.
  - `--check` refuses when G or H derives empty (node missing, corpus unreadable).
  - `--self-test` gains 8 rows (4 cap-read predicate, 2 run.sh-line, 2 last-match
    un-own), each with a null.
- `.github/CODEOWNERS`: drops `/tools/audit/briefs/COMMON.md` and
  `/dev/governance/roles/COMMON.md` (the ownerless lines) and the comment
  "COMMON.md is the finder's contract and is not policy (CLAUDE.md says so)", which
  CLAUDE.md's "Everything named here but dev/programme/HANDOVER.md is policy" and its
  role-contract COMMON.md row now contradict; owns `/tests/structure.py` and
  `/tests/cycle_lane.py` (precedent in the same block: stress.py, typing_ruler.py,
  ci_ratchet.py are owned graders).
- `tools/policy/field_coverage.mjs`: drops the `pinned tests/structure.py` DECLARED
  row (structure.py is now COVERED by an owner, no longer PINNED, so the row read
  DEAD). Its codeowners_gap row is left at main's text: editing it made a new citation
  of the retired path tools/audit/round6/, which `tests/layout.py --guard` refused
  (ci_predict LAYOUT new-reference); reverted in e1104aa9f1, guard 0 refusals.

## Why BLOCKED

Rule H at the head returns 6 graders: cycle_lane.py, entities.py, features.py,
stress.py, structure.py, typing_ruler.py (enumerator:
`python3 -I dev/audit/rounds/round6/D11/fix/codeowners_gap.py --check`, the
`# surface:` line's `budget grader(s)` and the `UNCOVERED` lines). Two stay unowned:

- `tests/entities.py` quotes coverage_budgets.json, features_frozen_budgets.json,
  machinery_budgets.json, policy_budgets.json, typing_budgets.json (the issue names
  it as the features-freeze reader).
- `tests/features.py` quotes structure_budgets.json.

Owning them puts every PR touching the two largest test scripts behind the owner's
review — a change in what a seat must do, so not made here. Owner rules one of:
(a) add `/tests/entities.py @tvofi` and `/tests/features.py @tvofi` to CODEOWNERS;
(b) narrow rule H (e.g. to a script that compares a measured value with a cap read
from the file — no syntactic shape found for that; a hand-kept exclusion list is the
shape step 8 refuses); (c) accept them as a stated residue in H's docstring.
Until then `--check` exits 1 at the head with `uncovered_files=2`.

No budget raise and no policy-file edit is in this branch. Not touched, and owed a
look by the round-12 fixer: `dev/governance/decisions/0008-a-seat-identity-distinct-from-the-owner.md:58`
repeats the stale "CLAUDE.md says COMMON.md is not policy" rationale; a decision is a
record (fixer.md step 10: a record that recounts stays as written), so whether to
annotate it is the orchestrator's call.

## Harness, before (base 346ae68de9) and after (head fde864d786)

Harnesses from refs/heads/r12pre/find/D11-k3 (harnesses/AE/harness/) and
r12pre/find/D11-k1 (harness/), run from the tree root with PYTHONPATH=tests/hastub:

| harness (sha1) | base | head |
|---|---|---|
| policy_owner_gap.py (a7cd02d89abea5025e713b0839ea59c873d3a11c) | policy_files=54, unowned_policy_files=1 (dev/governance/roles/COMMON.md) | policy_files=54, unowned_policy_files=0 |
| policy_owner_gap.py over CODEOWNERS.null (554dae1c3e4e…), null control | — | unowned_policy_files=11 (the matcher reads ownership) |
| G2_3.py (e75683561ba137a92e6ecb7f2a49e2c6a057c2d9) | policy files: 86, unowned_policy_files=1 (COMMON.md) | unowned_policy_files=0 |
| G1_1.sh (edf87f73b498fa0e566679477d698936f8c5809d) | grader_edit_owner_gated=0; owner structure.py 0, cycle_lane.py 0, entities.py 0 | grader_edit_owner_gated=1; owner structure.py 1, cycle_lane.py 1, entities.py 0 |
| G1_1.sh control arms (both ends) | budget_file_raise_refused_by_brg=1, grader_loosening_refused_by_brg=0, structure_py_green_grow_plus_clamp=1, grow_only=0 | same |

Tree's own rule, the new check (`codeowners_gap.py --check`):
- head code over base CODEOWNERS: exit 1, UNCOVERED = COMMON.md, cycle_lane.py,
  entities.py, features.py, structure.py (the failing test, first commit 038792b654).
- base code over base CODEOWNERS: exit 0, uncovered_files=0 (the gap invisible to the
  existing check, which is the finding).
- head code over head CODEOWNERS: exit 1, uncovered_files=2 (entities.py, features.py);
  surface 323 = 20 workflows, 204 exec'd, 28 imported, 5 run by path, 5 hooks,
  1 settings, 58 policy, 6 graders.
- base code over head CODEOWNERS (what CI's pinned step runs on this PR): exit 0.

## PROOF (hand mutants; no LINE_REVERT is drawn: `mutant_run.py --diff 346ae68de9...HEAD --list` prints nothing, dev/ is outside its draw)

Killing check K: `--self-test` exits 0, AND `--check` over head CODEOWNERS prints
exactly `tests/entities.py tests/features.py` UNCOVERED, AND over origin/main's
CODEOWNERS exactly the five above. Unmutated: PASS.

PROOF: 7/7 KILLED —
M1 CODEOWNERS revert, COMMON.md un-owned again: KILLED (head uncovered gains COMMON.md);
M2 CODEOWNERS revert, structure.py line dropped: KILLED (head gains structure.py);
M3 G,H dropped from the surface: KILLED;
M4 G,H pinnable: KILLED (head uncovered: entities.py only);
M5 comment lines read as code: KILLED (self-test red) — first run SURVIVED; the null
   row used an unquoted name QUOTED never matched; fixed in b74917b827, re-run KILLED;
M6 policy corpus not located (old paths): KILLED (base loses COMMON.md);
M7 commented run.sh lines counted: KILLED (self-test red).
Driver: the round-12 fixer should land it under dev/audit/harnesses/ (fixer.md step 18);
it was run from scratch here.

## Tests run (head fde864d786 unless stated)

- `closure.py select --diff $(git merge-base origin/main HEAD)`: MODE: SCOPED -- 2
  script(s) run (tests/entities.py, tests/harness_headers.py), 41 scoped out.
- tests/entities.py: ALL 3238 ENTITY CHECKS PASSED (at b74917b827; re-run at fde864d786:
  ENT2: ALL 3238 ENTITY CHECKS PASSED, exit 0).
- tests/harness_headers.py: ALL 112 HARNESS HEADER CHECKS PASSED.
- tests/structure.py: STRUCTURE RATCHET PASSED.
- codeowners_gap.py --self-test: 59 probes, 20 nulls, 0 wrong (plus 8 new rows ok).
- node tools/policy/field_coverage.mjs: FIELD COVERAGE ok (dead=0) after the row
  drop; DEAD=1 before it.
- node tools/policy/policy_lint.mjs: 0 errors across 58 policy files.
- node tools/policy/rules_sync.mjs --check: ok.
- python3 -I tests/layout.py --guard: 0 refusals at e1104aa9f1.
- tools/pr/ci_predict.py --base origin/main at e1104aa9f1: no red predicted (first run at
  fde864d786 predicted the LAYOUT red fixed in e1104aa9f1).

## What the round-12 fixer must still do to open the PR

1. Obtain the owner's ruling on entities.py / features.py (above) and apply it, or
   carry it as `pending owner confirmation`.
2. Delete PREWORK.md (a new unclassified tracked file: `tests/entities.py` would
   refuse it as forcing FULL).
3. Expect a BOOTSTRAP red in governance's field-coverage step: CI runs the base's
   pinned field_coverage.mjs (which still declares `pinned tests/structure.py`) over
   the base's codeowners_gap, which, with this CODEOWNERS, tags structure.py COVERED,
   so the base copy reads DEAD. Run `tools/pr/ci_predict.py --base origin/main`
   (CIP at e1104aa9f1: "no closures, fast, governance or instrument red
   predicted against 346ae68de9e2 (a data-file read is not seen)", exit 0 — it did not
   model this pinned-copy DEAD, so the risk stands until CI shows it) and answer by fixer.md step 5
   (split p1/p2 or register in unpinned data).
4. Land the mutant driver as a harness, `ci_predict.py --apply-inert` it, run
   `prepr.sh` scoped, write the body (`Closes #4595`), push via `app_push.sh`.
5. Root-cause seat (defect-root-cause.md) is not triggered by a released defect;
   the stale rationale dates from a801d7c7a6 (per the issue).
