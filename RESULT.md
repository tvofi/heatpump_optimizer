INCOMPLETE: join stands, gate running.

A handoff-wip/r13-removal-main e8facce373f4 (assistant removal)
B handoff-wip/r13-batch-0 3f607d02fef1d32a2cd5e1a9b1b6c02381d9d98a (on A: card-drawings, card-helpers, comfort-money, away-time)
D handoff-wip/r13-batch-d 4124d8825a8677ba74ba087dcd5823e995780c3a (on B: solve-inputs, plus a mend of five test calls)

## B at d4e0bf7cf6e1 (same production code as f04a62f592d0), each rc 0
entities 3527; doc_claims 493; features_actuation 767; features_surface 1406; features_inputs 414; features_cycle 116;
card ALL; card_drift; ledger_reads; nocopies; mutpins (empty pool); caps 25; claims; closure selftest 188; structure.
The rest of that list was stopped when the branch moved to f04a62f592d0.

## Replay, synthetic fixture, removal (aaf8770bb7fc) against main 4a56951fdb79, 5 paired reps
cpu_ratio median main 3.18, removal 3.06; loop_cpu_ratio median main 0.198, removal 0.192; both 1 of 219 red on the
same machine. The removal is not slower.

## Since, each rc 0
B at 3f607d02fef1: entities 3527; doc_claims 493; model 1232; actuation 769; surface 1406; cycle 123; guard_pins 1248;
structure; closure selftest; mutation table --max 0.
D at 4124d8825a86: entities 3527; doc_claims 493; features 6456; plan 714; model 1232; surface 1406; actuation 769;
inputs 414; dhw 226; cycle 137; guard_pins 1248; manual_plan 187; structure; closure selftest; mutation table --max 0.
Not run here to an end on any joined head: setup_qa_render and the browser lane. GitHub's.
Replay of the install-away fixture, removal against main: still running, no figure.
