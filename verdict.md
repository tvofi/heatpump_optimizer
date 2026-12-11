Fix review: merge 249f4f503b7262bebe4db6baed646399026657e7

bus-nonce: 3aa2699f4a87813faa6c11e599e2bb4d
pending-ci: gate

Round 3 review of PR #4175. This is a delta round over the reviewed head 5f7c80ee43938923fb3a9a7f183bf756d5526ed8, whose verdict was `merge`. Merge base: c2661b8329e35a662b0e2282c87f9cb5cbfbbfaf.

## Scope

The delta `git diff 5f7c80ee43 249f4f503b` has three parts:
- seven merges;
- `4d73ab4dfd`, which rejoins two lines in `config_flow.py` and `coordinator.py`;
- `966125d238`, which adds the PR's five card keys to the fi, nb and da tables in `www/heatpump-optimizer-card.js`.

Six merges are git-resolved: `git merge-tree --write-tree <p1> <p2>` equals the merge's tree for bc6bb0a3c1, 1e28fad385, cad558e7b2, 7842e1cdc4, 0ca06a5c7e and 249f4f503b. One merge is hand-resolved: `10acfc344b`, main faedc1c7cf into 7842e1cdc4. Its conflicts are in:
- `config_flow.py`, `coordinator.py`, `flow_lift.py` and `flow_meter.py`;
- strings and en/de/sv;
- `tests/config_flow_steps.py`.

The resolution also adds this PR's option keys to main's new `da.json`, `fi.json` and `nb.json`. The body's `## Head` lists exactly these hunks.

The widening is limited to the production code in that resolution, which could put reviewed code at a non-obvious risk:
- the metering page's refusal chain, `config_flow.py:3528-3529` at the head;
- `observe_water`'s merged signature and body, `flow_meter.py:337-360`;
- the coordinator's one call, `coordinator.py:6647-6648`;
- `FlowCurveBias`'s merged fields, `flow_lift.py:148-161`.

The risk: one side's refusal, field or `cooling` argument is silently dropped or shadowed. I read all four. Both sides are kept, `observe_water`'s body calls `observe_temps(..., house_heat_kw=read_house_heat_kw(reader, config, cooling))` and then `observe_cop(...)`, and the `cooling=` keyword follows the positional `meter`, `power_kw`.

## Evidence

- Hand mutants on the resolution, each applied alone to a `git archive` of the head (`ev/mut_*.diff`, `ev/mutants.txt`):
  - A: drop `cop_entity_needs_power` from the chain. `tests/config_flow_steps.py` reads `1 of 827 checks FAILED`, "a COP sensor without a power meter or a heat counter is refused ...".
  - B: drop `house_meter_refusal`. `2 of 827 checks FAILED`, "clearing house_supply_temp_entity while the house flow sensor stays set is refused ..." and the return-temperature twin.
  - C: drop `cooling=` from the coordinator's `observe_water` call. `tests/features_model.py` reads `1 of 165 ... FAILED`, "the cycle refuses the house meter's heat while the pump reads a cooling mode", with `{'heat': 5.22, 'cool': 5.22}`. `tests/features_inputs.py` stays green under C, so the kill is `features_model.py`'s.
  - Null at the head: `config_flow_steps` `ALL 827 checks PASSED`, `features_model` `ALL 165 ... PASSED` (`ev/null_*.txt`).
- Vacuous probe (`proto/vacuous-probe`), base c2661b8329, live PR body: `VACUOUS-PROBE: FAIL -- ... rule A 0, B 0, C 15 (16 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`). The body does record these sites (`## Mutation proof`), but in grouped form (`coordinator.py` 1230, 3347, ...), which the probe does not parse. Only `coordinator.py:5310` appears as a `file:line` key, and it is the one site the probe does not list.
- I re-ran all 16 sites myself at this head: `mutant_run.py --probe --diff c2661b8329...HEAD --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_inputs.py'`, one `--mutant '<file>:<line> LINE_REVERT'` per site, run in a worktree at 249f4f503b. Result: `16 PROOF ... killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`, rc=0 (`ev/probe16.txt`). No mutant survives, so step 1 has no survivor to list (`survivor_list.py`). The probe's C lines are a gap in the body's format, recorded under Findings.
- Merge with main: `git merge-tree --write-tree origin/main 249f4f503b` exits rc=0 at origin/main 13ff565ec0. Its stderr reads `MERGE-CLAIM: resolved tests/golden/claimed_drift.txt` and `LEDGER-MERGE: resolved` (`ev/merge_tree.txt`). GitHub's `mergeable_state: dirty` is that claim-file conflict, which the driver resolves (step 13), so it is not a block.
- Claims, VERSION, manifest and notes heading: `git diff c2661b8329...249f4f503b` is empty for `VERSION`, `manifest.json` and `RELEASE_NOTES.md`. The only claim-file line is the PR's own `config_flow` claim, unchanged from the reviewed rounds (`ev/version_claims.txt`).
- Head: REST `pulls/4175` reads head 249f4f503b7262bebe4db6baed646399026657e7, which the body's `## Head` names.
- Previous verdict's findings: one note only (root-cause-answered), carried as dismissed. Nothing is open.
- CI: `python3 tools/audit/seat/merge_train.py classify 249f4f503b7262bebe4db6baed646399026657e7 --pr 4175` re-run every ~75 s from 07:21 to 07:52 UTC, exit 3 every time, last line `WAIT 249f4f503b7262bebe4db6baed646399026657e7 pending: gate red: none` (`ev/classify_log.txt`). No red at this head. Only `gate` is pending, so it goes on the `pending-ci:` line. The relay posts the verdict only once CI is green at this head.
- Kernels: no `--kernels` run in this round. The delta's production code is the merge resolution's argument plumbing and refusal chain, not a solve, and the killing scripts above are float-free config and flag checks.
- Round 1 harness figures (`dev/audit/harnesses/r11_cop_source.py`) are not re-taken. Mutants A to C show the resolution keeps both sides' behaviour, and the PR's own production hunks are unchanged outside the resolved lines.

## Findings

- Note: body-format: the live body's `## Mutation proof` lists the 16 LINE_REVERT sites in grouped form (`coordinator.py` 1230, 3347, ...), which `vacuous_probe.py` cannot read: at this head it prints `FAIL ... C 15`. Re-run by the reviewer at 249f4f503b, all 16 read `PROOF` (`ev/probe16.txt`), so no mutant is vacuous. The round note reads a rule-C line as a block. Under fix-review.md C5, a gap in the body that hides no surviving mutant is paperwork and becomes a note; this conflict is recorded as pending owner confirmation. Carry: dismissed: substance verified by the reviewer's 16 PROOF run at this head; re-keying the sites as `file:line` lines is the body owner's edit
- Note: seat-comms: `seat_comms.sh loop 600` was stopped at the harness's background time limit during the CI wait. Heartbeats after that were not sent; ckpt and inbox ran at each step. Carry: dismissed: host limits of this seat
