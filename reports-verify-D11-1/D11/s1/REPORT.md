# D11-s1, round 13: the mechanism inventory (D11.M1)

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. 4 findings, 9 non-findings.

## Findings

### D11-s1-01 (medium): The cycle lane's payload budget admits a doubled plan payload; its own control no longer reddens

tests/cycle_lane.py passes a plan payload doubled by its own payload2x arm in 5 of 5 scenarios, because the recorded budgets admit 3.16 to 3.63 times the baseline reading.

The lane refuses only above 1.5 x record. The payload shrank to 41-47 % of its record and the record was not lowered; nothing asks for a re-record, and the lane's --self-check, whose payload2x arm fails at the baseline, is started by no CI step (D11-s1-02).

- Value: 5 scenarios (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s1/cycle_payload.py`)
- Metric: scenarios of cycle_lane.py whose payload_b reads ok under the lane's payload2x arm
- Perturbation: set each payload_b record in tests/cycle_budgets.json to the clean reading. Observed: 0
- Null control: 10, clean arm ok in 5 of 5 scenarios under both budget files (10 readings)
- Fix: Re-record payload_b in tests/cycle_budgets.json, and have the lane refuse or report a reading far under its record.

### D11-s1-02 (medium): Five tests/ gates carry a positive control that no CI step starts

A crash planted as the first statement of the control of 5 tests/ programs leaves every CI command that runs them at its former exit status, while the control run by hand exits 97.

selftest_wiring.py refuses an unstarted self-test under tools/ and under dev/ paths tools name, never under tests/. generality_matrix.py, house_plant.py, host_probe.py, setup_outcomes.py (--self-test) and cycle_lane.py (--self-check) are outside it; one of the five controls is already red (D11-s1-01).

- Value: 5 programs (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s1/hand_only.py`)
- Metric: tests/ programs whose control can crash while every CI command naming the program keeps its exit status
- Perturbation: add a tests/run.sh or workflow line that runs one of the five with its control flag, or call the control from its main(). Observed: layout.py and md_tables.mjs, which call theirs from main(), exit 97 under the same plant
- Null control: 2, tests/layout.py and tests/md_tables.mjs go red under the same plant
- Fix: Extend selftest_wiring.py's universe to tests/ and to the --self-check spelling, and start the five controls (nightly for the slow ones).

### D11-s1-03 (medium): Five gate verdict lines can be deleted with every control of the gate still green

With the statement that turns a computed red into a refusal removed, 5 of 5 gate programs accept a red input and no CI control turns red.

The controls test the functions that compute the red and not the exit that reports it: coverage_ratchet.py:473, cycle_lane.py:422, prelude.py:791, codescan_wait.py:179, ruleset_cutover.py:434. gate_controls.py removed all five at once beside 94 other refusals: tests/entities.py, doc_claims.py, harness_headers.py, closure.py selftest and check-wave-script.mjs reported nothing about any of the five. prelude and pr-contract (codescan_wait) are required members of the merge gate.

- Value: 5 programs (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s1/verdicts.py --with-controls`)
- Metric: gate programs that accept a red input with their verdict statement removed and no CI control of theirs red
- Perturbation: verdicts.py --with-case: the control also runs the entry point on the red input. Observed: 0
- Null control: 5, a green input is accepted and a red one refused by every unmodified program
- Fix: One entry-point case per program: planted red in, non-zero out. Add their verdict lines to selftest_mutants.py's plants.

### D11-s1-04 (medium): A quarter of the Python governance instruments' judging refusals have no positive control

260 of 986 judging refusals in 92 self-testing instruments can be removed, or are never entered, with the instrument's own self-test green; neutered together, they leave tests/entities.py, doc_claims.py, harness_headers.py and check-wave-script.mjs as green as before.

selftest_mutants.py plants 35 neutered refusals in 11 instruments; nothing measures the others. Usage errors and failed external calls are counted apart and are not in the number. Largest: merge_train.py 29 (no carry, conflict, missing row: each neutered alone, its self-test rc 0), doc_claims.py 25, replan.py 24, roster_edit.py 18. Files another CI program drives (ci_ratchet.py, closure.py, enumerate.py) are left out. Shell instruments are not counted. Five seat scripts have no control of any kind: wt_sync.sh, a1_dispatch_arms.sh, autofix_statuses.sh, ancestry_calls.sh, nightly_ha_local.sh. A site whose neutering is caught by a later refusal is still counted: the number bounds missing controls, not wrong acceptances.

- Value: 260 refusal sites (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s1/classify.py`)
- Metric: refusal sites that judge an input and survive neutering, or are never entered, under the instrument's own self-test
- Perturbation: refusals.py --perturb: add one self-test case for tools/plan/size_durations.py's empty-sample refusal. Observed: that site 1 -> 0, whole self-test green
- Fix: Run the census as a nightly report over changed instruments, and drive the listed sites of the instruments the merge gate runs first.

## Method

1. `inventory.py` lists every file of the step's universe with its role, refusal sites, starter and control (`inventory.tsv`).
2. `controls.py` and `other_controls.py` run each mechanism's positive control in a private clone with no GitHub token.
3. `refusals.py` neuters one refusal at a time and re-runs the instrument's self-test; `reach.py` does one logged run for the instruments whose self-test takes over 3 s; `classify.py` counts the refusals that judge an input.
4. `gate_controls.py` neuters the refusals of programs with no control, and every survivor of step 3, and runs the other programs that drive them.
5. `verdicts.py`, `hand_only.py`, `cycle_payload.py` and `cycle_self_check.py` measure the findings.

## Non-findings

- Every check class policy_lint.mjs runs turns its acceptance red when emptied: PIN 33, DRIVEN 1, ACCEPTED 0, SKIP 0, CRASH 0 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s1/other_controls.py policy_lint_mutants`)
- The 17 positive controls that are programs of their own are green (brief_lint, check-wave-script 383, selftest_mutants 35/35, selftest_wiring, codeowners_gap and others): red=0 of 17 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s1/other_controls.py`)
- Self-tests of the instruments pass in a clone with no GitHub token: controls=204, red=1 (always-fails.sh is red by design); class_ratchet.py timed out once at load 13 and passed alone in 692 s (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s1/controls.py`)
- No self-test under tools/ is left unstarted by a workflow: 185 self-testing, 185 wired, 0 unwired; 0 index gaps (`python3 -I tools/audit/seat/selftest_wiring.py --check`)
- The live rulesets equal the recorded ones: main needs only `gate` from app 15368, one approving code-owner review, no force push or deletion: differences=0 over 5 rulesets against tools/policy/fixtures/required-contexts.json; bypass actors of 23698884 are the deploy key and app 5094721, as decision 0011 records (`python3 dev/audit/rounds/round13/D11/s1/rulesets.py`)
- tests/entities.py drives the refusals of tests/nightly_status.py, tools/ci/ha_typing_bump.py and the verdict of tests/ci_ratchet.py, which their own controls miss or do not have: 14 new FAIL lines with 99 refusals neutered; doc_claims, harness_headers, closure selftest, ci_ratchet and check-wave-script stayed green (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s1/gate_controls.py null everything`)
- known open D11-s3-03 still reproduces: policy_lint --hooks exits 0 with pre-bash.sh replaced by `exit 0` (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s1/known_open.py`)
- known open D11-s3-01 does not reproduce at this baseline: pre-edit.sh:77-88 reads MultiEdit's edits[] and its self-test drives it: MultiEdit heading edit rc=2, plain Edit rc=2, MultiEdit body line rc=0 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s1/known_open.py`)
- tests/layout.py and tests/md_tables.mjs start their own control from the plain CI call: nulls_red=2 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s1/hand_only.py`)

## Mechanism inventory

One row per family; `inventory.tsv` has one line per file.

| mechanism | refuses | runs | control | left uncovered |
|---|---|---|---|---|
| ruleset 23698884 on main | a merge without `gate` green or without one code-owner approval | GitHub | policy_lint required-contexts, fixture against live | bypass actors: the CI token cannot read them, the check prints UNCHECKED |
| rulesets 22628467, 23937752, 28726563, 28726572 | force push and deletion of main; v* tag writes; toolchain/stable pushes | GitHub | the same record | the same |
| `gate` (ci.yml, tools/ci/gate.py) | any required member not success at this head and base | pull request, main | gate.py --self-test | none found that fails open |
| `prelude` (tools/ci/prelude.py) | a context it cannot plan | both | --self-test | its exit (D11-s1-03) |
| codescan_wait.py (pr-contract) | a new code-scanning alert at the head | pull request | --self-test | its verdict (D11-s1-03) |
| policy_lint.mjs, 20 classes | see CHECKS | both | policy_lint_mutants.mjs, 33 pinned, 1 driven | the hook tally (D11-s3-03) |
| brief_lint.mjs, check-wave-script.mjs | roster, carry and playbook citations; wave-script branches | both | their own fixtures, each run | - |
| tests/structure.py | a metric above its budget | both | tests/entities.py | - |
| tests/coverage_ratchet.py | coverage under its floor | both | entities.py, budget table only | every comparison and the exit (D11-s1-03) |
| tests/cycle_lane.py | a cycle cost above 1.5 x record | both | --self-check, by hand only | payload channel dead (D11-s1-01), exit (D11-s1-03) |
| setup_outcomes.py, host_probe.py | a bad house; a changed probe | pull request, nightly | --self-test, by hand only | D11-s1-02 |
| claim files, env_drift.py | unclaimed golden drift | both | tests/entities.py | - |
| tools/pr/ (prepr, push, app_*) | bodies, heads and identities | seat | --self-test, all green | shell refusals not counted |
| merge_train.py, merge_pr.sh | head moved, no carry, conflict, no row | seat | --self-test | 29 refusals of merge_train.py (D11-s1-04) |
| tools/plan/ | a plan that breaks its rules | seat, main | --self-test | 24 refusals of replan.py (D11-s1-04) |
| ruleset_cutover.py | a ruleset write that did not land | owner | --self-test | both readbacks' exits (D11-s1-03) |
| hooks in .claude/settings.json | kill by name, version edits, generated files, a red corpus at Stop | seat | --self-test through --hooks | D11-s3-03 |

## Coverage

inventory.py opens every one of the 1956 files and writes inventory.tsv: kind, refusal sites, what starts it, its control. Mechanisms then had their control run (controls.py, other_controls.py) and their refusals neutered one at a time (refusals.py, 814 sites) or logged on entry in one run (reach.py, 1173 sites in 54 slower instruments; 13 whose self-test reads its own text had their never-entered sites neutered instead). Refusals in .mjs/.js programs were not neutered one by one: policy_lint's by its own mutants, the rest by running their controls. Known open: D11-s3-01 (not reproduced), D11-s3-03 (reproduced). C1: the whole step was measured afresh.

Enumerator: `python3 tools/audit/check_scopes.py --repo . --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 --seat D11-s1`; 1956 of 1956.

## Limits

Shell instruments: their refusals were neutered or logged too, but text alone cannot part a refusal from self-test code or from `|| return 1` after a failed call, so no shell number is reported. Refusals in .mjs/.js programs were not neutered one by one. Two controls (pre-bash.sh, class_ratchet.py) ran in clones another run of this seat was editing; proof_watch.py's 17 sites were measured again in fresh clones with the same result, three replan.py sites too. The box was loaded by this seat's own runs (load1 up to 17); every reported value is a count or a ratio of counts. thread_factor above 1.05 in a harness is its worker threads waiting on subprocesses, not BLAS. `gate` in the required-check path was read from the tree and the API; no merge was attempted.

## Leads

- D11-s2: `dev/governance/decisions/0011-app-authored-identity.md` hpo-ledger bypass, 'The owner's setup': says app 5094721 is an always-bypass actor on ruleset 22628467 as well; the live ruleset lists no bypass actor
- unknown: `tests/cycle_budgets.json` payload_b: the plan payload reads 41-47 % of its record on all five labels; whether the shrink was meant is not measured here

## Exposure

GitHub API, read only: the repository's five rulesets, branch protection of main. Repository history (git log of tests/cycle_*). The harness clones hold the full baseline tree, earlier rounds' files included; none was opened, though CI commands that execute files under dev/audit/rounds/round4 and round6 were run.
