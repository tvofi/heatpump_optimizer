Fix review: merge fe33cb9ef9bc36d77197e72f3610bc9a0ddd4ecf

bus-nonce: 889ff3fcf5a790a9abeb765e0e9308b5

Round: first review of #4350 (production hotfix), full review of the PR's own diff `git diff bd62f0945b9f213e990139188f4ef5e89edadc45 fe33cb9ef9bc36d77197e72f3610bc9a0ddd4ecf` (coordinator.py, solve_gate.py, tests/manual_plan.py, four mutation-ledger pins, a structure re-record that only lowers rows, a delivery row).

## Evidence

- RESULT head: live PR head read over REST is fe33cb9ef9bc36d77197e72f3610bc9a0ddd4ecf; review_carry.py 5cb4b7f5bfd5ff28be8972e1d4d961980fe24a8f fe33cb9ef9bc36d77197e72f3610bc9a0ddd4ecf prints CARRY (the only branch-only commit after 5cb4b7f5 is the bot's `ci: merge main`). ev/review_carry.txt, ev/HEAD.txt.
- RESULT merge: `git merge-tree --write-tree origin/main fe33cb9ef9bc36d77197e72f3610bc9a0ddd4ecf` rc 0 against origin/main bd62f0945b9f213e990139188f4ef5e89edadc45; no conflict.
- RESULT CI: GitHub CI is starved; classify prints `WAIT fe33cb9ef9bc36d77197e72f3610bc9a0ddd4ecf pending: gate red: none` (ev/classify.txt). Per the owner ruling of 2026-12-16 this seat reads ciproxy/4350-5cb4b7f5 RESULT.md in place of the gate: `VERDICT: PASS`, run.sh rc 0 `MODE: SCOPED -- 32 script(s) run, 11 scoped out`, selftests rc 0, structure/policy_lint/brief_lint/closure-no-copies rc 0 (ev/ciproxy_RESULT.md). It carries to this head (CARRY above). No owed red is present (ev/owed_reds.txt lists the owed set; classify names no red).
- RESULT failing-first: production at the merge base with the head's test gives `4 of 159 manual plan checks FAILED`, including `FAIL the returned indoor reading is published before the solve runs  [at solve=[False] pushes=0]` (ev/mutants2.txt). At the head: `ALL 159 manual plan checks PASSED` (ev/head_manual_plan.txt).
- RESULT mutants (my own, ev/mutants.txt, ev/mutants2.txt), each killed by tests/manual_plan.py:
  coordinator.py:5991 guard to `if False:` -> 4 FAIL; reads_ahead `return True` (always publish) -> 2 FAIL, the null control among them (`pushes=1`); reads_ahead `!=` to `==` -> 5 FAIL; coordinator.py:851 marker keep reverted -> 1 FAIL (`the early publish keeps the setup refresh's first-solve marker`); keep_first_solve_marker guard deleted (always returns payload) -> 1 FAIL; keep_first_solve_marker guard `if False:` -> rc 1, UpdateFailed KeyError 'first_solve_pending_since' on the steady-cycle row; early publish moved after the solve -> 3 FAIL. Every mutant fails on the reason the fix states (publish timing, null control, marker keep).
- RESULT vacuous probe: `VACUOUS-PROBE: PASS -- 2 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT null control: the row `null control: reads that change nothing publish nothing before the solve` is ok at the head and is killed by the always-publish mutant, so it is not vacuous. The D12 census also requires every unconfigured source to publish nothing early.
- RESULT kernels: `cloud-setup.sh --kernels python3 tests/manual_plan.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels.txt).
- RESULT D12 matrix: the changed lines read only `reading_ok` (READING_SOURCES) and the control mode. The test enumerates every distinct READING_SOURCES key from the module, not from a literal list (indoor, lower floor, floor return, buffer tank, DHW, outdoor; asserts >= 6 and equality with the set). Each key is tested in three states (configured and returning, configured and dropping, unconfigured), for AUTO and ECONOMY (publish ahead) and COMFORT (no early publish), with the marker present and absent. Buffer, DHW, the second zone (lower floor) and each optional sensor are covered by their keys. Secondary heat, mixing valve, emitters and cooling do not reach the guard. No reachable row is missing.
- RESULT stale/invented state: the early payload is the existing `_publish_uncycled` build (`_with_sensor_advisor(_build_data_dict())`), the same constructor as the cycle's own payload. Its `reading_ok` comes from `_thermal_view`, the same source as the guard's comparison. Plan fields are the previous solve's, carried with their honest `plan_age_minutes`/`plan_stale`. Nothing is synthesised, and the first-solve marker is kept, so the card does not claim a plan before one lands. The guard compares like with like, so a steady install takes no extra publish (null control).
- RESULT side effect checked: `_publish_uncycled` is also called by `async_apply_held` (coordinator.py:6064). That path now also keeps a first-solve marker if one is published, which matches the docstring (no plan lands on an uncycled publish). It reaches the publish only with a plan base in hand (`overlay_only`), and the marker is dropped by the next cycle's payload as before. Judged sound, no defect.
- RESULT ratchet: `STRUCTURE RATCHET PASSED` rc 0; the budget diff lowers class_excess_loc, max_class_loc and module_excess_loc by 2 each and raises nothing (ev/structure.txt). typing_ruler: `ALL 9 typing-ruler checks PASSED`, `ALL 12 typing-ruler source checks PASSED`.
- RESULT claims: golden drift and `env_drift.py --all` both print `NO UNCLAIMED DRIFT: 57 scenario(s)` and `NO STALE FIXTURE: 57 committed fixture(s)`. Neither claim file is touched; VERSION, manifest and RELEASE_NOTES.md are untouched (ev/untouched.txt, empty stat).
- RESULT archscore: `Architecture score: dS -0.0006 WORSENS (inadmissible: coord_footprint 2520->2521)` (ev/archscore.txt). The +1 is the single guard statement in `_async_update_data`. The decision lives in solve_gate, and the body lists the payments tried; the one I would add, folding the guard into `_publish_uncycled`, moves the same statement. I judge it architecture-sound under fixer.md step 17: no new entity read path, InputReader stays the only reader.
- RESULT actuator: the diff adds no refusal on an actuator write (step 16 n/a).

## Notes

- Note: body-figures: the body's Figures quote `module_excess_loc` 21508 -> 21506, measured at an earlier base. At this head after the main merge the diff reads 21497 -> 21495; it is still a down move of 2. Carry: dismissed: paperwork, the re-record is correct at the head
- Note: body-stale: the `## Head` section repeats its 5cb4b7f5 paragraph twice and names earlier heads; this head is fe33cb9e, carried by review_carry. Carry: dismissed: paperwork, no code effect
- Note: ledger-counts: the four mutation-ledger pins quote failure counts from pin time (e.g. GUARD_OFF failed=5). At this head I measured 4, and every pinned mutant is still killed. Carry: dismissed: evidence, not a finding

## Findings

none
