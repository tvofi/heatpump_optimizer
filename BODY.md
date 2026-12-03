Refs #2731: the round-11 roster lists it in this group's `issues` and in no group's `fixes`, so this pull request does not close it.

pr-contract.yml's eight `gh` reads (PR naming, body, author, title, pull JSON, commits, red check-runs) now run as `python3 -I tools/audit/seat/gh_read_run.py gh api ...`, and the runner joins the job's base restore beside `gh_read.py`, so one transient answer (#2579's non-JSON `invalid character 'S'`) is retried under gh_read's 4-read, 5/15/45 s rule instead of failing the contract. field_coverage.mjs's two `pending` declarations are dropped: both entries are now graded in the derived set. The git transport half is already on main (`merge_train.py` `_reads_retried`, `gh_read.run_git_retry`).

Alternatives: arming the runner in tests.yml's `graders-head-copy` instead of a `_PT_EXEMPT` reason lost because every read pr-contract hands it needs `pull-requests: read` or `checks: read` and that job's token holds `contents: read` only (the same reason `budget_raise_gate.py` and `codescan_wait.py` carry); an arm there would read only metadata the runner never reads in pr-contract.

Repair round (the two reds CI measured at a53a2deb01):

- `tools/pr/ci_predict.py` `pinned_runs` cut a run line's argv at any `|` or newline, quoted or not, and kept a `$(...)`'s closing `)` with the shell after it, so the wrapped reads' jq filters raised `ValueError: No closing quotation` and `--self-test` crashed. The line is valid shell, so the parser is fixed, not the workflow: the argv now runs to an unquoted `;`, `&`, `|`, `)` or newline. Rewriting the workflow lost: the reads' jq filters carry `|` by their nature, and the parser would still misread the next valid line that quotes one. The eight reads grade no file, so they join `GRADER_EXEMPT` beside `codescan_wait.py` (three `run_key`s: no flag, `--jq`, `--paginate --jq`), and `grader_gaps`'s token check skips an exempt run, which the arm never makes.
- `tools/audit/seat/gh_read_run.py` leaves INERT for `tests/closure.py`'s `INERT_EXCEPT`, beside `gh_read.py`: tests/entities.py opens it as a pathspec of pr-contract's base restore, the `codeowners_gap.py` route, and closures job 143720684597 was UNDER-SCOPED on that read while closures-autofix ended skip-merge-failed (INERT and read). Removing the read instead lost: the census and graders-head-copy rule exist to read that restore. `tests/closures.json` records it in tests/entities.py's closure by a Linux `./tests/derive_closures.sh --single tests/entities.py --record-only --out-dir D` then `python3 tests/closure.py merge --in-dir D --partial --allow-failures`, and its `inert_reads` row is dropped. The recording's timing row reads `rc: 1`, kept as recorded: the run's one failure was `every tracked file is either measured or deliberately classified` naming gh_read_run.py, the classification this merge supplies; the plain `--single` path refuses to merge a failed recording, hence the two steps.
- `refs/heads/handoff-wip/r11-gh-read-prcontract-wire` held the previous round's BLOCKED.md commit 3a581c4189, from which a53a2deb01 does not descend, so this round made no fast-forward step push; the return step deletes that ref.

## Head

db0be6a20db71bbffa71d04d76b21bebbecf19fd, on origin/main 7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c, measured 2026-12-03 00:32 UTC. `git merge-tree --write-tree origin/main HEAD` reports no conflict, so main is not merged in.

## Mutation proof

- Repair, parser: the new self-test case `pinned_runs reads a quoted |, a quoted newline and a closing ) as the shell does` was added before the regex change and read `FAIL ... ["ValueError('No closing quotation')"]` against the old `([^;&|\n]*)` argv pattern; with the fix, `ok`.
- Repair, exemption: with the parser fixed and no `gh_read_run.py` `GRADER_EXEMPT` entries or gap skip, `python3 tools/pr/ci_predict.py --self-test` read `FAIL every pinned run line is runnable as CI runs it (null control: no gap)` naming all eight reads' `repos/${GITHUB_REPOSITORY}/...` argument; with them, `ok`.
- Repair, closure: before the merge, `PYTHONPATH=tests/hastub python3 tests/entities.py` read `1 of 2854 ENTITY CHECKS FAILED`, the failure `FAIL every tracked file is either measured or deliberately classified [these force the FULL suite when touched: tools/audit/seat/gh_read_run.py]`; after it, `ALL 2854 ENTITY CHECKS PASSED`.
- Workflow reverted to main's (`git checkout origin/main -- .github/workflows/pr-contract.yml` in a detached worktree of 39dca10afc): `node tools/policy/field_coverage.mjs` exits 1, `DEAD registry: DECLARED pinned tools/audit/seat/gh_read.py is no longer in the derived set` and the same for `gh_read_run.py`, `FIELD COVERAGE REFUSED`.
- Same tree, `PYTHONPATH=tests/hastub python3 tests/entities.py`: `FAIL every gh command in pr-contract runs through gh_read_run.py, restored from the base (#2731)` naming all 8 bare sites and `tools/audit/seat/gh_read_run.py is not restored from the base`.
- `_PT_EXEMPT`'s new entry deleted (head before 39dca10afc): `FAIL every pinned grader given a token runs its own copy under the Actions token on the pull request` with `unarmed=['tools/audit/seat/gh_read_run.py']`.

## Null control

- Parser change over main's workflows: `pinned_runs` on every `.github/workflows/*` file at origin/main, old pattern against new, dumped as JSON: `cmp` printed `MAIN-IDENTICAL`, so the change moves no run main already had. At the head, the new pattern adds exactly the eight `gh_read_run.py` runs, each argv as the shell splits it; the old pattern raised on pr-contract.yml.
- Main at 95e30c6d: `tests/entities.py` `ALL 2851 ENTITY CHECKS PASSED`; `field_coverage.mjs` `FIELD COVERAGE ok` with both entries printed `pending` (dead=0).
- In-test controls at the head: one read unwrapped refuses exactly that site; the runner's pathspec removed refuses on `is not restored from the base` alone.
- Predicate domain (census): 18 generated run lines (bare, `$(...)`, pipe, `;`, `&&`, single and double quoted `gh`, `env A=1`, `gh pr view`, tab, a continuation before and after the prefix, a comment, `GH_TOKEN`/`gh_read_run.py`/`./gh`/`tools/gh`/`x-gh` lookalikes, another program's argv, the runner without `-I`), each read as expected.
- Predicate domain (parser): the self-test case drives a `$(...)` closed then followed by `= "$H"`, a quoted `|`, a quoted newline after a backslash continuation and a trailing redirect; main's workflow files (`git ls-tree --name-only origin/main .github/workflows/`) are the rest of the corpus, read identically.

## Figures

- `python3 tools/pr/ci_predict.py --self-test`: rc 0, 115 `ok` lines, no FAIL (at a53a2deb01: crashed on `No closing quotation`).
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: `ALL 2854 ENTITY CHECKS PASSED`.
- `python3 -c "import json;d=json.load(open('tests/closures.json'));print('tools/audit/seat/gh_read_run.py' in d['closures']['tests/entities.py'], 'tools/audit/seat/gh_read_run.py' in d['inert_reads']['tests/entities.py'])"`: `True False`.
- gh read sites in pr-contract.yml: 8, all wrapped. Rule: `_grr_census` in tests/entities.py, every `gh` command word in the job's comment-stripped, continuation-joined run blocks.
- `node tools/policy/field_coverage.mjs`: `RESULT read=62 ignored=29 declared_none=40 blind=0 dead=0 refused=0`, `FIELD COVERAGE ok` (main: declared_none=38 with 2 pending).
- `python3 -I tools/audit/seat/gh_read_run.py --self-test`: 13 checks, 0 failed.
- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: FULL` (reason: `tests/closure.py changes the gate itself`): a gate-file diff the gate cannot scope, left to CI by fixer.md step 5; tests/entities.py and ci_predict's self-test, the scripts the repair reaches, ran green above.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. No production file changed, so no architecture score is owed.

## Unpinned sites

`prepr.sh` step 6d with `MUTANT_IN_PLACE=1 MUTANT_CMD="python3 tools/pr/ci_predict.py --self-test"` at db0be6a20d: 2 survivors, both lines of the new self-test case itself, not of the fix.

- `tools/pr/ci_predict.py:2101` STMT_DEL, `got = [repr(e)]`: the `except ValueError` arm runs only when `pinned_runs` raises, which the fixed parser does not; under the old argv pattern it is what turns the crash into the named FAIL the mutation proof shows. Unreachable on a passing tree, so no check kills its deletion.
- `tools/pr/ci_predict.py:2102` STMT_DEL, the `ck(...)` call: deleting a self-test's own assertion removes that check, and nothing counts ci_predict's self-test checks. The fix's own line, the argv pattern in `pinned_runs`, is not a survivor.

## Red checks

- `tests / closures` (at a53a2deb01): `UNDER-SCOPED: tests/entities.py really reads 1 file(s) the committed closure does not list: tools/audit/seat/gh_read_run.py`, repaired above. Cheaper detector: the diff added the pathspec that entities.py opens; prepr.sh ran with `PREPR_SKIP_CLOSURES=1`, so only CI's strace recording measures the read, and closures-autofix cannot repair an INERT file. No cheaper detector exists short of the Linux `--single` recording this repair ran (2481.5 s, the `seconds` its timing row in tests/closures.json records), which prepr.sh skips by ruling; recorded, nothing built.
- `governance / instrument-self-tests` (at a53a2deb01, not in the owed set; named because the diff's scope selected it): `ci_predict.py --self-test` crashed, repaired above. Cheaper detector: running `python3 tools/pr/ci_predict.py --self-test` locally on any diff touching a restoring job's run lines finds it; the same self-test is that detector, and a seat that ran it before the handoff would have seen the crash. Recorded, nothing built.
- `governance / policy-docs`: inherited from main, not this diff. Its `machinery_ratchet.py --check` step refuses on `FAIL target nonproduction_merges ... <= 430 + band 5`, which `--head origin/main` reproduces; PR #4012 re-anchors the target and clears it. This diff changes no input of that metric.
- `budget-raise-gate / budget-raise-gate`, `tests / mutation`: inherited, not this diff. They are red only on other pull requests' commits that this branch reaches through its merge of origin/main (69f58421a8), every one an ancestor of origin/main: for example 4a794c531d and 8f0227deef (budget-raise-gate), fa850004ba and 84dc8298ad (mutation). Rule: `gh api repos/tvofi/heatpump_optimizer/commits/<sha>/check-runs` over `git rev-list 19a1d2835f..a53a2deb01`, filtered to `conclusion == "failure"`. This branch's own commits (2dea27e3, 39dca10a, a53a2deb at its head) carry neither.
- `tests / typing`: inherited from main, not this diff. It is red on main's own commits 31a741bb04 (`ci: re-record closures`) and 58e856be0b (`record: the delivery row for #4006`), both ancestors of origin/main and neither an ancestor of this branch's head; the body lint's ancestry read reaches them, and no commit this branch adds carries it (the same `check-runs` read over `git rev-list $(git merge-base origin/main HEAD)..db0be6a20d`).

## Forward-carry

none

## Friction

none

## Approval

.github/workflows/pr-contract.yml is code-owned: this merges only on the owner's approving review at its head.
