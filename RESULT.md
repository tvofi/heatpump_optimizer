INCOMPLETE: join stands, gate running.

A handoff-wip/r13-removal-main 7ed87f5640390f9d614ff794074958311dc8bd8e (assistant removal)
B handoff-wip/r13-batch-0 f04a62f592d0c4e0d7746cb96e9c0cf3f27dd1b8 (on A: card-drawings, card-helpers, comfort-money, away-time)
D handoff-wip/r13-batch-d 99d2bceb4addc42240006fd991aa4fa7b6c4fb99 (on B: solve-inputs, plus a mend of five test calls)

## B at d4e0bf7cf6e1 (same production code as f04a62f592d0), each rc 0
entities 3527; doc_claims 493; features_actuation 767; features_surface 1406; features_inputs 414; features_cycle 116;
card ALL; card_drift; ledger_reads; nocopies; mutpins (empty pool); caps 25; claims; closure selftest 188; structure.
The rest of that list was stopped when the branch moved to f04a62f592d0.

## Replay, synthetic fixture, removal (aaf8770bb7fc) against main 4a56951fdb79, 5 paired reps
cpu_ratio median main 3.18, removal 3.06; loop_cpu_ratio median main 0.198, removal 0.192; both 1 of 219 red on the
same machine. The removal is not slower.
