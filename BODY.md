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

Repair head `86952667926e0f5fb70ea3f72ab8e0a0044f3f56` (this seat, three commits on `46536c9627fda06ce579e2b68925514c33b4e6b8`; checks run at it 2026-12-17, origin/main `1a50e099de2c2955cd79d06721002e18b7d9e1fc`). The ci_time runs were taken on `46536c96`'s tree; neither repair commit touches `tools/coverage/` or any script either run measures:
- `dev/governance/config/machinery_budgets.json` gains this pull request's `exemptions` entry (ci_time 2351 -> 1065 s), with its evidence at `dev/audit/rounds/round11/evidence/4332-ci-time.md`; appended under the orchestrator's ruling of 2026-12-17 under mandate 7761231887 (scope all), as ratchet-budgets.md's owner exemption states.
- `.github/workflows/tests.yml`: the "Refuse a measurement that never happened" step moves after the pinned grader, and the grader is gated on `steps.covjson.outcome == 'success'`. Ahead of the grader it broke `codeowners_gap.py --check`'s pin on `tests/coverage_ratchet.py` (the `governance / policy-docs` red).
- `tests/entities.py`: the queue comment's first sentence (over 40 words) split, the `tests / fast (3.14, 3/4)` red from `doc_claims.py`'s comment ratchet.

`46536c9627fda06ce579e2b68925514c33b4e6b8` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4332.md`. The authored code head is `97ee8f2163cd2a0c2aff1f73569a747cb3d3c786`.

`424159b186db42ede2394d4fd01f27e5163a7826` merges origin/main `1a50e099de` into the authored code head `97ee8f2163cd2a0c2aff1f73569a747cb3d3c786` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

Measured at 97ee8f2163cd2a0c2aff1f73569a747cb3d3c786, cut from origin/main 2d8a4d093dd1c80de57d256f61254b739e57fd56. Local figures were taken 2026-12-17 between 11:45Z and 15:00Z on a 4-CPU container (`nproc` 4).

## Mutation proof

The diff adds no `.py` line outside `tests/`, so `prepr.sh`'s mutant draw is empty. The shell lines were mutated by hand, and each mutant tree ran `PYTHONPATH=tests/hastub python3 tests/entities.py` in full:
- M1 (revert the lane count to plain `nproc`, which reads `OMP_NUM_THREADS=1`) gives `1 of 3114 ENTITY CHECKS FAILED`: `FAIL the coverage lanes' queue runs each script once, longest-timed unit first [... no walls.tsv: first unit '' (want one plan line) ...]`. The default lane count is 1, so the queue never runs.
- M2 (sort the queue by plan position only, `-k2,2n`) gives `1 of 3114 ENTITY CHECKS FAILED`: `FAIL the coverage lanes' queue runs each script once, longest-timed unit first [... first unit '\nreuse\tfeatures\n' (want doc_claims then plan_view) ...]`.
- The unmutated head gives `ALL 3114 ENTITY CHECKS PASSED`.

## Null control

**Same measurement, before and after.** The pre-change instrument (`git show origin/main:tools/coverage/coverage_tree.sh`) and the head's were run as `W5P_WORK=$(mktemp -d) bash <instrument> fast` on the same checkout. Each `coverage.json`, with its `meta` key dropped, was graded by `python3 -I -S tests/coverage_ratchet.py --coverage <json>`.
- `cmp` reports the ratchet output identical: sha1 3d40a3d84800f48ea7bbe4f7d9c01753115d54c2 for the old instrument, the new cold run and the new walls-ordered run. The meta-less JSON is also identical: sha1 7d01fa0de7f2f36796ae2e4a71ba07daf797eb3c for old vs new cold.
- **Strictly one tree:** the old instrument was re-run on the head tree 97ee8f2 itself (its wall, 3764 s, overlapped other jobs on the host and is not a timing figure). Its ratchet output sha1 is 3d40a3d84800f48ea7bbe4f7d9c01753115d54c2 and its meta-less JSON sha1 is 7d01fa0de7f2f36796ae2e4a71ba07daf797eb3c, both identical to the new runs'. The first old-instrument run, at the parent commit, differed from the head only in this PR's `tests/entities.py` check, which is stub-driven.
- The ratchet reads `package coverage 99.54 % ... (32825/32976 statements)`, `config_flow.py coverage 100.00 %` and `every module >= 95.0 % (0 below)` in each.
- The comparison's own null: re-combining the new run's per/ without `.coverage.features_plan` changes the ratchet output (`package coverage 99.04 % ... (32659/32976 statements)`), and `cmp` reports the difference. A dropped or duplicated script would have shown.
- The serial reference `W5P_LANES=1` is untouched. The existing re-validation and ledger checks in `tests/entities.py`, which drive one lane, still pass.

## Figures

**Exemption entry, re-measured by this seat** (one tree, `46536c9627fda06ce579e2b68925514c33b4e6b8`; 4 CPUs; coverage 7.18.0 per `tests/requirements-coverage.txt` in `$W5P_WORK/site`; the two runs back to back, 2026-12-17 15:11Z-16:08Z):
- before, enumerator: `git show 1a50e099de2c2955cd79d06721002e18b7d9e1fc:tools/coverage/coverage_tree.sh > old.sh; W5P_WORK=$(mktemp -d) bash -c 'a=$(date +%s); bash old.sh fast; echo $(( $(date +%s)-a ))'` -> 2351 s.
- after, enumerator: `W5P_WORK=$(mktemp -d) bash -c 'a=$(date +%s); bash tools/coverage/coverage_tree.sh fast; echo $(( $(date +%s)-a ))'` -> 1065 s.
- (2351 - 1065) / 2351 = 0.547, above the 0.2 threshold; `machinery_ratchet.py` prints `#4332 exempt: ci_time improved 0.5470`. The predecessor's 3331 -> 1522 s was not carried.
- Same measurement: `coverage.json` without `meta` sha1 `95e1f4e66131...` in both runs, and `tests/coverage_ratchet.py --coverage` output identical by `cmp` (`package coverage 99.54 % ... (32934/33085 statements)`, `every module >= 95.0 % (0 below)`). A dropped script would have changed both (the comparison's null control is under Null control).
- Ratchet with the entry: `python3 tools/audit/machinery_ratchet.py --check --base origin/main --head HEAD --pr 4332` exits 0: `exempt HEAD: #4332 exempt: ci_time improved 0.5470`, target line `info target nonproduction_merges 419 <= 406 + band 5`. `--measure` with the same arguments prints `"exempted": ["HEAD"]`.
- Null control: the same tree with the entry's `pr` set to 4333 (a scratch commit, not pushed): `--measure` prints `"exempted": []`, and `--check` exits 1 with `FAIL target nonproduction_merges 419 <= 406 + band 5` and `machinery_ratchet: refused`.
- `python3 tools/audit/machinery_ratchet.py --self-test`: `72 checks, 0 failed`.
- CODEOWNERS pin: `python3 -I dev/audit/rounds/round6/D11/fix/codeowners_gap.py --check` reads `PINNED tests/coverage_ratchet.py`, `uncovered_files=0` at the repair head. Null: at `46536c96` (refusal step ahead of the grader) it reads `UNCOVERED tests/coverage_ratchet.py`, `uncovered_files=1`, `REFUSED`.

**CI, before** (the tests workflow's `coverage` job on main's pushes since 2026-12-14). Enumerator: `for id in $(gh api "repos/tvofi/heatpump_optimizer/actions/workflows/ci.yml/runs?branch=main&event=push&per_page=100&created=>=2026-12-14" --jq '.workflow_runs[].id'); do gh api "repos/tvofi/heatpump_optimizer/actions/runs/$id/jobs?per_page=100" --jq '.jobs[]|select(.name=="tests / coverage" and .completed_at!=null)|[.html_url,.conclusion,(((.completed_at|fromdate)-(.started_at|fromdate))/60|floor)]|@tsv'; done`
- Slowest completed runs: 87 min (49497018320), 86 min (49954184334), 85 min (49986958733), 82 min (49317494604, 49295434142).
- Run 50016699754: "Measure the tree" never completed.

**Where the 87-minute run's time went.** Enumerator: `gh api repos/tvofi/heatpump_optimizer/actions/jobs/152378290745/logs | grep -oE 'ran tests/[a-z_]+\.py exit=[0-9]+ wall=[0-9]+s'`
- The three-lane split: `features` 2705 s alone, `boost_drift_replay` 776 s alone, the rest 5129 s.
- Sum 8611 s; the rest lane is the critical path.

**Local, same tree.** Enumerator: `W5P_WORK=$(mktemp -d) bash -c 'a=$(date +%s); bash <instrument> fast; echo $(( $(date +%s)-a ))'` with coverage installed per `tests/requirements-coverage.txt` into `$W5P_WORK/site`.

| run | wall | vs old |
|---|---|---|
| old instrument | 3331 s | — |
| new, cold (no walls.tsv, plan order) | 1522 s | −54 % |
| new, ordered by the cold run's walls.tsv | 1693 s | −49 % |

- Per-script seconds rise under four busy lanes: `features` 1283 → 1469 / 1397, `entities` 1315 → 1445 / 1354. The cut is the critical path, not per-script cost.
- The cold run measured faster than the ordered one on this host. Both sit near the longest-script bound of about 1400–1470 s plus per-script combines; no claim is made that the ordering beats plan order here.

**Projection onto CI's slowest runs** (arithmetic on the enumerated per-script figures, not a CI measurement):
- FULL plan (49497018320): four lanes are bounded by max(`features` 2705 s, 8611 / 4 = 2153 s), so about 45 min plus per-script combine and contention, against 87 min.
- Floor re-validation (49986958733, 85 min): pass 1 measures `entities` (2028 s) alone, then pass 2 re-measures 27 scripts (sum 5865 s, `features` 2268 s). Four lanes give about 2032 + 2268 s, so about 72 min. That is under the 90-minute cap but not under the 60-minute target; see Friction.

**What CI will measure:** the first push after merge misses the cache, because the key hashes `coverage_tree.sh`, and runs cold. Later pushes order by walls.tsv.

## Red checks

- `governance / policy-docs`: caused by this pull request. Its new refusal step ran ahead of the pinned grader, so `codeowners_gap.py --check` read `tests/coverage_ratchet.py` as UNCOVERED; the merge base reads it PINNED. Repaired at the head (see Head and Figures). A cheaper detector exists: the same check runs locally in under a second, and no countermeasure is built (recorded finding: the detector exists; it was not run before the handoff).
- `tests / fast (3.14, 3/4)`: caused by this pull request. `tests/doc_claims.py`'s comment ratchet refused one new sentence over 40 words in `tests/entities.py`. Repaired at the head. The brief's pre-handoff 40-word check is the cheaper detector, and it already exists; no countermeasure is built (recorded finding).
- `pr-contract / pr-contract`: red because this body answered `none` above the two reds; answered by this section.
- `tests / nightly-status`: main's lane, graded on `main`; not caused by this diff.

## Forward-carry

none

## Friction

- coverage-revalidation: cost: the floor re-validation path stays sequential: pass 1, grade, then pass 2. Its projected worst (about 72 min) misses the under-60 target that the FULL path meets. The lever is to give pass 1's idle lanes the reused scripts speculatively, into a side directory adopted on a floor FAIL and discarded on a pass. Its ledger and `ci_ratchet` accounting of discarded executions is a design question, not a mechanical one. Carry: dismissed: pending orchestrator ruling on a follow-up group for the re-validation path; the projection and its arithmetic are under Figures
- machinery-target: contradiction: this non-production pull request is past the round's `nonproduction_merges` target unless it carries its own `exemptions` entry, whose `pr` could not exist before the relay opened #4332. Resolved by the orchestrator's ruling of 2026-12-17 (mandate 7761231887, scope all); the entry and its re-measurement are under Head and Figures. Carry: dismissed: resolved in this pull request
- prepr: cost: the closures step was skipped (`PREPR_SKIP_CLOSURES=1`, owner ruling s6-batch194 P616); closures-autofix covers the pull request. Carry: dismissed: owner ruling, no action owed

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

