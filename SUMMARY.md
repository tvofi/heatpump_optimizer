STATUS: FINAL
# D4 verifier, lens 2 of 3 (V2 independent), R12 pre-intake
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, detached worktrees. Input: r12pre/find/D4-k1 (3), -k2 (12), -k3 (4) = 19 findings, all examined.
Started 2026-12-19 16:16 UTC, final ~16:50 UTC. load1 1.0-4.1 during runs (per line in verdicts.jsonl); every reading used is a count or a ratio, so none depends on contention.

## Tally
confirm 19, refute 0, void 0. Security/privacy findings dropped: 0.
For every finding, the finder's harness gave its stated baseline, perturbed and null readings exactly. An independent harness with its own metric (in verdicts.jsonl `independent`) agrees the defect exists.

## Severity votes that differ from the finder
- D4-k2-A2 medium -> low: freq_control.resolve_reading uses a number entity's own min/max over the configured Hz range (200/200 readings learn with attributes present), so an inverted pair stops learning only in sensor-only setups.
- D4-k2-C2 low -> hygiene: real plan sensors always publish `currency` (sensor.py _PlanSensorBase), so the mis-typed card option renders garbage only with stub plan states or combined with C1 (own count 0 of 3 with plan states shaped like real ones).

## Scope corrections for the judge/fixer
- D4-k1-1: getBBox boxes overlap in exactly the finder's 35 cells (max 2.41 px), but the drawn glyph shapes never touch (min gap 0.49 px). A fail under the box criterion, not a visible collision.
- D4-k1-2: the overlap also holds at 768x1024 when measured with element getBoundingClientRect (0.63 px, 12/12 cells). The finder's Range-box detector rounds it away, so its null control holds only for its own method. 1280x800 is 0.44 px.
- D4-k1-3: the perturbation (pipes tabindex -1) drops keyboard pipe removal and is not shippable. The finder's suggested fix (each pipe's stop after its source box) is the right shape.
- D4-k2-A6: with price_source=entity, price_entity is also marked optional and refused blank, so the perturbation moves the problem rather than removing it. The page text states that the token is Tibber-only.
- D4-k2-B1: a seam the finder missed: assistant_flow.py:398 also returns stored_value_out_of_range, whose text ("range was widened") is wrong in that context.
- D4-k2-C1: understated. The 23 attrRaw call sites also read resolveEntity("space"), so a wrong space_entity loses those attributes too.
- D4-k3-2: 2.63:1 is for HA's default --primary-color; the ratio is theme-dependent.
- D4-k3-3: drop the div.empty sub-item, which inherits the host size and is on-scale under HA's 14 px body. 6 seams remain.

## Limits
No real Home Assistant frontend: reachability was argued from production code paths (ordinary card renders, config-flow schemas), not from a live instance. Browser grids were limited to the cells each finding's command names; the D4-k1-3 null control over 5184 other cells was not re-run.
