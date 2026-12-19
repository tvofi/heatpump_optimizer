`tests / coverage` ran at its 90-minute cap on main's pushes; push run 50016699754 (at 2d8a4d09) was cancelled in "Measure the tree", left no `coverage-json`, and the required `tests / coverage-ratchet` went red on "Artifact not found for name: coverage-json" with no code cause. This PR cuts the stage's wall time without changing what it measures, and makes `coverage-ratchet` name a missing measurement.

**Where the time went.** `tools/coverage/coverage_tree.sh` ran its scripts in three fixed lanes: `features`, `boost_drift_replay`, and the rest. The split dates from when `boost_drift_replay` took 2925 s. On the 87-minute push run 49497018320 it took 776 s, while the rest lane (`entities` 2123 s, `features_plan` 1459 s and 25 more) ran serially for about 85 minutes. Two of the runner's four CPUs sat idle for most of the job. No script outside the ratchet's input is measured (the `fast` stage's DERIVED rule is unchanged), and `arch_score*` is already excluded.

**The change.**
- Every lane now claims its next unit from one shared queue (an atomic rename). There is one lane per CPU: `nproc` is counted with `OMP_NUM_THREADS`/`OMP_THREAD_LIMIT` unset, because GNU `nproc` obeys the `OMP_NUM_THREADS=1` the script exports and would otherwise count one.
- Units are ordered longest first by the wall seconds the base's `per/walls.tsv` recorded. The stage now writes that file beside `provenance.tsv`, and it travels in the existing per-script cache entry. Untimed units follow the timed ones in plan order.
- `plan_view` and `doc_claims` stay one unit, in plan order.
- `W5P_LANES=1` is still the serial reference.
- `coverage-ratchet`'s download step is `continue-on-error`. A new step then fails the job with `coverage did not produce its artifact (coverage job: <result>; cancelled or timed out before its upload)` and runs nothing from the pull request.
- `timeout-minutes` is unchanged at 90.

**Alternatives and why each lost:**
- A matrix of coverage shards plus a combine job: it adds jobs and a cross-job artifact merge, against the machinery target's one-in-one-out rule. The same-runner queue reaches the bound set by the longest script, `features`, without adding jobs.
- Re-weighting the fixed three lanes by hand goes stale the way the 2925 s split did.
- Raising `timeout-minutes` alone fixes nothing.

## Head

`3b975923fabf980c0f27c13ce89fa40fe84353ca` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

Body-only repair at `3b975923fabf980c0f27c13ce89fa40fe84353ca` (topic r11-4332-red-1219): the three `## Friction` ids and the `## Red checks` lines for `pr-contract / pr-contract`, `gate` and `tests / nightly-status`. No commit is added; the head and its code are unchanged.

`3b975923fabf980c0f27c13ce89fa40fe84353ca` merges main `88f91c7` into the previous head: an automatic merge by the orchestrator, no resolution. The reviewed code is unchanged.

`c63c4430aaf839f9a15abc7d89b76a32af4c30fb` merges the authored code head `ebabef2cb4feaa7f261a6830a90cab17dc3a5bab`.

`ebabef2cb4feaa7f261a6830a90cab17dc3a5bab` is the head measured. It is the round-1 head c61608198765ebd96a7cc877d91595376959d3d8 plus one commit, the repair of the round-1 block (verdict ref probe/rev-4332-385bb765):
- `tests/entities.py`, check "the coverage stage's per/walls.tsv times every measured script and carries each reused script's base wall": the stage's per/walls.tsv must equal scripts.tsv's measured walls, plus each reused script's base wall (a planted 4321 no stub run measures). This pins M4 and M5.
- `tests/entities.py`, check "under four lanes a lane's refused script fails the coverage stage before it writes coverage.json": the late-descendant refusal is driven with `lanes="4"`. The stage must exit non-zero and leave no coverage.json. The null control is the waited-for four-lane run, which exits 0 and writes it. This pins M9 and M10.
- The existing one-lane late-descendant check now also asserts the refused run's non-zero exit. No existing condition was removed.
- `_coverage_revalidation` returns one more element: the exit status, whether coverage.json was written, the written walls.tsv, scripts.tsv's measured walls and the reused scripts.

No production or instrument line changed in this repair. origin/main at 7bf6b58b01cadd64932a6dca8465409a5f97a8c6, 2026-12-18T11:03Z.

## Mutation proof

The PR's shell lines are mutated by hand with the reviewer's harness, not the fixer's. The harness is `ev/crv_harness.py` at probe/rev-4332-385bb765 (dc8aa7eabe53), and the mutants are its `ev/mutants.py`. Each harness execs tests/entities.py's coverage block. The reviewer's slice ends before the late-descendant checks, so a companion slice `crv_harness_late.py` runs the same file with its end anchor at "# The recorded budget is the every-script-measured-once count", which takes in the late-descendant checks. Command: `python3 ev/mutants.py <harness> M4 M5 M9 M10`, run from the checkout.
- **Before**, with tests/entities.py at c6160819: M4, M5, M9 and M10 each read `SURVIVED` under both harnesses.
- **After**, at the head:
  - M4 (walls.tsv written to /dev/null) is `KILLED`: `FAIL the coverage stage's per/walls.tsv times every measured script and carries each reused script's base wall [walls.tsv {} ...]`.
  - M5 (the `reused` branch drops the script) is `KILLED` by the same check, with the reused script missing from walls.tsv.
  - M9 (`measure ... || true` in `lane()`) is `KILLED` under the late harness: `FAIL under four lanes a lane's refused script fails the coverage stage before it writes coverage.json [bound 0: rc 0, coverage.json True (want non-zero, none) ...]`.
  - M10 (`run_plan`'s rc check after the lanes' wait made `true`) is `KILLED` by the same check, with the same detail.
  - Under the reviewer's own slice, M9 and M10 still read `SURVIVED` at the head. Its end anchor stops before the late-descendant block, where the new check sits.
- The earlier mutants still die under the late harness at the head: M1, M2, M3, M7 and M8 are `KILLED`.
- The unmutated head passes all 6 slice checks, and `PYTHONPATH=tests/hastub python3 tests/entities.py` passes in full (see Figures).

## Null control

**Same measurement, before and after**, on one tree. The tree is 46536c9627fda06ce579e2b68925514c33b4e6b8, and the record is `dev/audit/rounds/round11/evidence/4332-ci-time.md`. The pre-change instrument (`git show 1a50e099de2c2955cd79d06721002e18b7d9e1fc:tools/coverage/coverage_tree.sh`) and the head's ran back to back as `W5P_WORK=$(mktemp -d) bash <instrument> fast`.
- With `meta` dropped, each coverage.json has sha1 95e1f4e6613123cb5ff67ab356a5fd921c5310eb, old and new.
- `python3 -I -S tests/coverage_ratchet.py --coverage <json>` prints output of sha1 58b74c468420fbd64692b73eefd71b25d56d2492, old and new.
- `cmp` reports both pairs identical. A dropped or duplicated script would change the union and so both sha1s.
- The serial reference `W5P_LANES=1` is untouched.
- The new checks' own nulls: the walls check plants a base wall of 4321 that the stub's 0 s measured walls cannot produce. The four-lane refusal check requires the waited-for four-lane run to exit 0 and write coverage.json.

## Figures

**CI, before** (the tests workflow's `coverage` job on main's pushes since 2026-12-14). Enumerator: `for id in $(gh api "repos/tvofi/heatpump_optimizer/actions/workflows/ci.yml/runs?branch=main&event=push&per_page=100&created=>=2026-12-14" --jq '.workflow_runs[].id'); do gh api "repos/tvofi/heatpump_optimizer/actions/runs/$id/jobs?per_page=100" --jq '.jobs[]|select(.name=="tests / coverage" and .completed_at!=null)|[.html_url,.conclusion,(((.completed_at|fromdate)-(.started_at|fromdate))/60|floor)]|@tsv'; done`
- Slowest completed runs: 87 min (49497018320), 86 min (49954184334), 85 min (49986958733), 82 min (49317494604, 49295434142).
- Run 50016699754: "Measure the tree" never completed.

**Where the 87-minute run's time went.** Enumerator: `gh api repos/tvofi/heatpump_optimizer/actions/jobs/152378290745/logs | grep -oE 'ran tests/[a-z_]+\.py exit=[0-9]+ wall=[0-9]+s'`
- The three-lane split: `features` 2705 s alone, `boost_drift_replay` 776 s alone, the rest 5129 s.
- Sum 8611 s; the rest lane is the critical path.

**Local, same tree** (46536c96, 4 CPUs). The before and after commands are the ones in `machinery_budgets.json`'s `exemptions` entry for 4332; the timing lines are in `dev/audit/rounds/round11/evidence/4332-ci-time.md`.

| run | wall | vs old |
|---|---|---|
| old instrument | 2351 s | — |
| new instrument | 1065 s | −55 % |

- Per-script seconds, old → new: `entities` 1023 → 1017, `features` 946 → 917, `features_plan` 659 → 638, `boost_drift_replay` 240 → 208. The cut is the critical path, not per-script cost.

**Projection onto CI's slowest runs** (arithmetic on the enumerated per-script figures, not a CI measurement):
- FULL plan (49497018320): four lanes are bounded by max(`features` 2705 s, 8611 / 4 = 2153 s), so about 45 min plus per-script combine and contention, against 87 min.
- Floor re-validation (49986958733, 85 min): pass 1 measures `entities` (2028 s) alone, then pass 2 re-measures 27 scripts (sum 5865 s, `features` 2268 s). Four lanes give about 2032 + 2268 s, so about 72 min. That is under the 90-minute cap but not under the 60-minute target; see Friction.

**What CI will measure:** the first push after merge misses the cache, because the key hashes `coverage_tree.sh`, and runs cold. Later pushes order by walls.tsv.

**This repair** (head above):
- `PYTHONPATH=tests/hastub python3 tests/entities.py` at the head: `ALL 3136 ENTITY CHECKS PASSED`, rc 0. Its `FAIL a3:*` lines are the planted-defect arms of passing checks.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tests/doc_claims.py`: `ALL 473 checks PASSED`, which includes the 40-word comment ratchet.
- `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`, because no production line is added.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: FULL`, because `.github/workflows/tests.yml` changes the gate. That is left to CI.


## Red checks

- `governance / policy-docs` (head 46536c96, run 50083157063): "REFUSED: 1 file(s) a workflow executes or loads carry no CODEOWNERS owner; own each above, or restore it from the base before every PR-reachable job runs it, or the pull request can change the check it is graded by (#1515)", listing `UNCOVERED tests/coverage_ratchet.py`. Cause: the log's own: a script the workflow executes, `tests/coverage_ratchet.py`, had no CODEOWNERS owner and was not restored from the base. Introduced on this branch by its `tests.yml` change; commit c528b77b ("refuse a missing artifact after the pinned grader, not before it") edited `tests.yml` again, and the check is green at the head. Cheaper detector: `python3 -I dev/audit/rounds/round6/D11/fix/codeowners_gap.py --check` run locally after any `.github/workflows/` edit; standing cost about 2 s (its CI step ran 15:05:37 to 15:05:39) plus one line in the fixer's pre-handoff list.
- `tests / fast (3.14, 3/4)` (head 46536c96, run 50083157063): "FAIL no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet)  [REFUSE tests/entities.py: long units 405 -> 406; new: \"The lanes' shared queue (R11): under four lanes every script of the ...\"; REFUSE scope total: long units 2259 -> 2260]", `>>> FAILED: python3 tests/doc_claims.py`. Cause: a comment this PR added to `tests/entities.py` held a sentence over 40 words. Introduced and fixed on this branch: commit c528b77b edited `tests/entities.py`, and the shard is green at the head. Cheaper detector: run `python3 tests/doc_claims.py` locally before handoff; standing cost 266 s on CI (its measured wall), once per handoff.
- `tests / nightly-status` (head 46536c96 and head c6160819: "NIGHTLY FAILED: mutation-ledger-plan, mutation-ledger-push, slow failed last night."; head 3b975923, job 155312112524: "NIGHTLY FAILED: mutation-ledger-push failed last night.", scheduled run 50195428148 at main 322be45). Cause: the job grades main's nightly lanes (`mutation-ledger-plan`, `mutation-ledger-push`, `slow`), not this diff. This diff touches `.github/workflows/tests.yml`, a reporter input, so the red is answered here; the failing lanes are nightly.yml jobs this diff does not change. Finding: no cheaper detector exists for this pull request, since the failure is not in its diff; it stays red until the nightly lanes pass on main.
- `pr-contract / pr-contract` (head 3b975923, job 155373987111, 2026-12-18T18:48Z): "`## Friction` id `coverage-revalidation` names no policy file", the same for `machinery-target` and `prepr`; `gate` (job 155376704343) deferred to it: "FAIL pr-contract / pr-contract: failure (run 50346142569)". Cause: this body's three Friction ids were free keys, not policy files `--normalize-friction-keys` resolves; the entries now key on `dev/governance/rules/gate-scoping.md`, `dev/governance/rules/ratchet-budgets.md` and `dev/governance/roles/fixer.md`, body only, head unchanged. Cheaper detector: `node tools/policy/policy_lint.mjs --pr-body <body.md> --head <sha>` before the body push, which body_push.sh and update_pr.sh already run, refuses these ids on this body. Standing cost about 2 s per body push. Carry: dismissed: the detector exists and is wired, no action owed
- `code-scanning alert 78 (py/redos)`: open on `refs/heads/main` before this branch and in no file this diff touches; this PR did not cause it. #4335 (R11-HOTFIX-CODESCAN) closes it. The cheaper detector: the same CodeQL query runs only in CI's CodeQL workflow; a local run needs the CodeQL CLI and a database build, minutes per push. Carry: R11-HOTFIX-CODESCAN
- `code-scanning alert 80 (py/redos)`: open on `refs/heads/main` before this branch and in no file this diff touches; this PR did not cause it. #4335 (R11-HOTFIX-CODESCAN) closes it. The cheaper detector: the same CodeQL query runs only in CI's CodeQL workflow; a local run needs the CodeQL CLI and a database build, minutes per push. Carry: R11-HOTFIX-CODESCAN
- `code-scanning alert 81 (py/redos)`: open on `refs/heads/main` before this branch and in no file this diff touches; this PR did not cause it. #4335 (R11-HOTFIX-CODESCAN) closes it. The cheaper detector: the same CodeQL query runs only in CI's CodeQL workflow; a local run needs the CodeQL CLI and a database build, minutes per push. Carry: R11-HOTFIX-CODESCAN
- `code-scanning alert 82 (py/redos)`: open on `refs/heads/main` before this branch and in no file this diff touches; this PR did not cause it. #4335 (R11-HOTFIX-CODESCAN) closes it. The cheaper detector: the same CodeQL query runs only in CI's CodeQL workflow; a local run needs the CodeQL CLI and a database build, minutes per push. Carry: R11-HOTFIX-CODESCAN
- `code-scanning alert 83 (py/incomplete-url-substring-sanitization)`: open on `refs/heads/main` before this branch and in no file this diff touches; this PR did not cause it. #4335 (R11-HOTFIX-CODESCAN) closes it. The cheaper detector: the same CodeQL query runs only in CI's CodeQL workflow; a local run needs the CodeQL CLI and a database build, minutes per push. Carry: R11-HOTFIX-CODESCAN
- `pr-contract / pr-contract` (head c6160819, runs at 2026-12-17T23:38Z and 2026-12-18T02:04Z): "check `governance / policy-docs` is red and `## Red checks` does not name it", then the same for `code-scanning alert 78 (py/redos)`. Cause: this body lacked those lines at the time; both are named above now, and the later pr-contract run at this head passed. The cheaper detector exists: `node tools/policy/policy_lint.mjs --pr-body` run before the body push, which open_pr.sh and update_pr.sh already run; this red came from alerts and reds that arrived after the push. Carry: dismissed: answered here, no action owed

## Forward-carry

none

## Friction

- `dev/governance/rules/gate-scoping.md`: cost: (coverage re-validation path) the floor re-validation path stays sequential: pass 1, grade, then pass 2. Its projected worst (about 72 min) misses the under-60 target that the FULL path meets. The lever is to give pass 1's idle lanes the reused scripts speculatively, into a side directory adopted on a floor FAIL and discarded on a pass. Its ledger and `ci_ratchet` accounting of discarded executions is a design question, not a mechanical one. Carry: dismissed: pending orchestrator ruling on a follow-up group for the re-validation path; the projection and its arithmetic are under Figures
- `dev/governance/rules/ratchet-budgets.md`: contradiction: (machinery target) `python3 tools/audit/machinery_ratchet.py --measure` at 2d8a4d09 printed `nonproduction_merges` 422 against `target` 406. This non-production pull request therefore carries an `exemptions` entry in `machinery_budgets.json`, for the measured ci_time cut of 2351 s → 1065 s (−55 %) at 46536c96. The entry is approved at merge under mandate 7761231887, scope all. Carry: dismissed: approved under mandate 7761231887 (scope all), no action owed
- `dev/governance/roles/fixer.md`: cost: (prepr) the closures step was skipped (`PREPR_SKIP_CLOSURES=1`, owner ruling s6-batch194 P616); closures-autofix covers the pull request. Carry: dismissed: owner ruling, no action owed

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none



