# State (second seat)

Code is final at 696222f63be0a7b842de07785a25aa5b996f62be, on `handoff-wip/r13-step-kernel`. It holds main as of 4989674191.
Live review F1 (the split between circuits): repaired, `valve_store._at_one_water`; the reviewer's own runs agree.
Live review F2 (batch time): one circuit needs no split, the sharing ends when nothing changes, the lift's clip and mask cost half. The capped batch is 1.07 (one circuit), 1.13 (two floors) and 1.16 (three groups) of main's, from 1.25 to 1.31; single steps and houses without a capped source are level. The harness's `--time` now has a batch arm. It also showed the ceiling's certificate costing a tenth of a batch without a valve; that is repaired (3 us against main's 11).
Live review F3 (a source of 0 kW): repaired; 1600 steps with 0 and -1 kW are finite.
Live review F4 (the freeze of the test scripts): the step-kernel checks moved to tests/features_surface.py, where the table puts them; `tree_refusals` is [], tests/entities.py passes whole.
Done: prepr passes on BODY.md; features_model, features_surface, entities, class_ratchet, doc_claims pass at the final head; equality per commit; finders' harnesses at both ends; archscore dS +17.8556; mypy strict clean; mutation sites pinned or triaged, `--max 0` passes; no-copies and structure pass.
Next: the rest of the scoped gate (stress and harness_headers last), then RESULT.md says done.
Ruled out: clamping the tank's share at 0 for a source without a limit; `slab_at_rest` for the experiment's linear branch and `thermal_model.lower_zone_at_rest` (another last bit; another quantity); skipping by "the source is at its limit" (a step's mean hides capped sub-steps); making up only the circuits' sum (F1); skipping the delivery without the source where the shared water is warmer than the tank (the test costs what it saves); one mean per sub-step in the lift (batches mix rows over and under the curve).
