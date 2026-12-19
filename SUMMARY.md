STATUS: FINAL

D4 verifier, lens 1 of 3 (V1 reproduce: re-run each harness as its header states, re-run its perturbation and null control, attack the method). Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, detached worktrees; harnesses taken from r12pre/find/D4-k1, -k2, -k3.

Findings received: 19 (k1: 3, k2: 12, k3: 4). Security/privacy findings dropped: 0.

Verdicts: confirm 19, refute 0, void 0, unresolved 0. Every baseline reading matched the finder's number exactly, every perturbation moved its metric (and, where a revert was run, it returned to baseline), and every null control held. The metrics are deterministic geometry, colour or schema counts; load1 ranged 0.3-5.1 on nproc=4 and did not change any count. A sample (k2-A2 inverted_pairs.py, k2-C card_config.mjs) was re-run a second time by this seat at load1 2.49 and read the same.

Method notes, recorded for the judge and the other lenses (none refutes):
- D4-k1-1: the metric counts overlapping text boxes; Roboto digit ink is ~7-8 of 11 units, so at 0.8 em pitch the glyphs touch or just clear. Low fits.
- D4-k1-2: 0.7 px overlap against a 0.5 px threshold. Chromium rounds text box heights after scaling, so the 0 at 768/1280 (the null control) comes from that rounding and does not show the layout is sound there.
- D4-k1-3: the up-and-not-right rule passes both row-major and column-major reading; every focusable stays reachable.
- D4-k2-A2: when a number entity with min/max attributes is configured, those attributes replace the options range, so the inverted range bites only on the sensor-only path or with an entity lacking the attributes. Low-medium fits better than medium.
- D4-k2-A5: for night_above_day and day_window_empty, BandViolation.numbers holds the conflicting submitted values rather than an accepted range. --perturb-reword raises IndexError when run without a code argument.
- D4-k2-A1: real HA NumberSelector also refuses an over-max submit ("Value X is too large"), naming neither currency nor bound, so the effect is not stub-only.
- D4-k2-B1: the perturbation adds a placeholder the flow never supplies, and the metric counts any placeholder as a bound.
- D4-k2-C1: runs on the tests/card_rig.mjs DOM stub; the logic is card-only. It needs the user to actively pick a wrong entity (the picker offers every integration sensor); a missing id is rescued by plan_kind discovery.
- D4-k2-C2: reachable only from Lovelace YAML; ["EUR"] still displays correctly, so 2 of the 3 accepted cases have a visible effect.
- D4-k2-C3: the TERM regex is broad; several of the 13 fields are self-explanatory series toggles. The null control checks label resolution, not helper text.
- D4-k2-C4: adding the integration filter would also exclude a user's own template wrapper sensor; the picker stays searchable.
- D4-k3-2: the card's own comments record --primary-color at 2.63:1 against #fff, so the effect shows on HA's default theme. The perturbation's crit fill only shows that the metric moves; it is not a fix colour.
- D4-k3-3: the div.empty 16px comes from the stub's host font (HA body is 14px, on the scale), so the count is 6 without it in real HA.
- D4-k3-4: the claim's prose says 6 states; the finder's run files and this re-run show 8.

Per-finding readings, perturbed readings, null controls and reasons: verdicts.jsonl.
