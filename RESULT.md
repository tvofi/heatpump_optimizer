Land done: 7d91f77b2e28fa633bd6153bbb264e72d1d08ebc

Pins: five, all in plan_step.py read_instants, commit on refs/heads/handoff-wip/r13-forecast-day:
- tests/mutation_ledger/killed_by/plan_step.py/read_instants.BOOLOP.7fe7b9d0.json
- tests/mutation_ledger/killed_by/plan_step.py/read_instants.CMP_BOUND.22d28486.json
- tests/mutation_ledger/killed_by/plan_step.py/read_instants.GUARD_OFF.22d28486.json
- tests/mutation_ledger/killed_by/plan_step.py/read_instants.GUARD_OFF.7fe7b9d0.json
- tests/mutation_ledger/killed_by/plan_step.py/read_instants.RETURN_DEL.aa399f14.json

Survivors: none. No check is owed in tests/features_inputs.py.
Line reverts: coordinator.py:271 and coordinator.py:4854 both killed by tests/features_inputs.py (mutant_run --probe).
No merge of main. Body Forward-carry names dev/programme/rosters/wave-r13-groups.json because the body lint requires a file there.
The red history was not read in this box (PREPR_SKIP_CODE=1 drops policy_lint); it is read before the merge.

Last lines of the check (bash tools/pr/prepr.sh <body> --pr-group R13-INTAKE-R12-RESIDUE, PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1):
```
  skip     push order             no origin/r13-forecast-day yet; the push creates it, so pass BODY.md to --body-file after it
  skip     ancestry reds          no origin/r13-forecast-day on the remote, fetched now; the push creates it, so no commit of this branch has check runs to read
  skip     receipt                PREPR_SKIP_CODE set, so no full run and none written
  skip     receipt ref            PREPR_SKIP_CODE set, so the code lane did not run and none written
PRE-PR: 7d91f77b2e28fa633bd6153bbb264e72d1d08ebc 000000000000000000 rc=0 elapsed=104s; full log: <prepr-log> (PREPR_VERBOSE=1 prints it on stdout)
rc=0
```
