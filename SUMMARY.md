STATUS: FINAL
# R12 pre-intake verifier — D4, lens 3 of 3 (V3: reach and class)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, detached worktrees. Input: 19 findings from
r12pre/find/D4-k1 (3), -k2 (12), -k3 (4). Security/privacy findings dropped: 0.

Result: 19 confirm, 0 refute, 0 void. Every finder harness reproduced its baseline count, every
own perturbation moved it in the stated direction, every null control held except where noted.
All readings are counts or ratios (contention-immune); load1 0.66-7.5 recorded per line in verdicts.jsonl.

| id | base -> perturbed | verdict | V3 severity / class | V3 notes |
|---|---|---|---|---|
| D4-k1-1 | 232 pairs/35 cells -> 0 | confirm | low / hygiene | reach real (1 caller of valueAxis); boxes overlap, glyphs never touch (min gap 0.71 px); full 5400-cell grid not re-run |
| D4-k1-2 | 12 pairs -> 0 | confirm | low / hygiene | wider than stated: with Roboto (HA's font) overlap at 1280 too, so the "375-only" null control depends on the fallback font; seam rule too narrow (SETUP_CHIP_LINE wrapped page-name lines also collide) |
| D4-k1-3 | 21 steps/12 cells -> 0 | confirm | low / bug | DOM order comes from card markup; font-independent |
| D4-k2-A1 | 4 unscaled/4 refused (HUF) -> 11/11, 3/3; SEK 0 | confirm | medium / bug | real NumberSelector applies the same max; limited to the 20 currencies in currency._UNITS_PER_SEK |
| D4-k2-A2 | accepted 1/caught 13 -> 4/10 | confirm | medium (lower edge) / bug | inverted freq range matters only on sensor-only installs (0/200 readings kept); number-entity installs use entity min/max (200/200); pair rule misses non-mirrored ordered pairs |
| D4-k2-A3 | 4 split groups -> 0 | confirm | low / hygiene | schema order is render order; rule over-counts on the DHW page |
| D4-k2-A4 | 1 -> 0 | confirm | low / hygiene | section title includes "flow", partly mitigating |
| D4-k2-A5 | 6 -> 5 | confirm | low / hygiene | passes F3's fail clause, fails its pass clause; perturbation crashes without a code argument; count keys on string text only |
| D4-k2-A6 | 1 -> 0 (4-page path) | confirm | low / hygiene | HA has no conditional-required marker; search stops at entry creation, not first plan |
| D4-k2-B1 | 28 -> 27 | confirm | low / hygiene | stored_value_out_of_range half reachable; scenario_invalid_number half driven by NaN, which HA JSON cannot carry, and NumberSelector bounds refuse 13/13 finite probes first |
| D4-k2-B2 | 5 -> 4 | confirm | low / hygiene | seam rule complete |
| D4-k2-C1 | 3 -> 0 | confirm | medium (lower edge) / bug (proposed) | reachable via the real editor picker; grep over-includes translation lines |
| D4-k2-C2 | 3 -> 0 | confirm | low / hygiene (proposed) | narrow reach: production always publishes currency on the space plan sensor (sensor.py:1620, :1713), card reads it first: 0/2 malformed probes render with it, 2/2 without |
| D4-k2-C3 | 13 -> 12 | confirm | low / hygiene (proposed) | term regex over-includes plain labels; strict acronym/physics regex gives 4 of 23 |
| D4-k2-C4 | 4 -> 3 | confirm | low / hygiene (proposed) | seam rule complete |
| D4-k3-1 | series_split 4, marks<3 2 -> 0, 0 | confirm | medium / bug | lanes on by default (what_if true); literals ignore theme |
| D4-k3-2 | min ratio 2.63 -> 6.54 | confirm | medium (borderline low) / bug | chip only with scenario savings on (off by default); no property/rule stated (proposed: grep var(--primary-color, 1 hit); stated null control cannot detect it; banner half unmeasured |
| D4-k3-3 | 7 -> 0 | confirm | low / hygiene | receipt-total is em-scaled (follows scale); tile .empty depends on host size, unconfirmed without HA frontend |
| D4-k3-4 | 3 -> 0 | confirm | low / bug (proposed over hygiene) | shadow root blocks HA globals; present in 8 grid states, not 6 |

Limits: no Home Assistant frontend locally; real-HA reach is argued from code and HA selector semantics,
not a real-frontend render. D4-k1 font-dependent readings were also re-taken with Roboto (@fontsource/roboto 5.0.8).
