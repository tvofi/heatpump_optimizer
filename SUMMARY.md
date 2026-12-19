STATUS: FINAL
# R12 pre-intake judge, D0 (price optimality)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Inputs: r12pre/find/D0-k1..k3 (3 findings), r12pre/verify/D0-L1..L3. Security/privacy dropped: 0. Duplicates: 0 (checked against every judged dimension on r12pre/judge/*).

| finding | votes | judge re-run | ruling |
|---|---|---|---|
| D0-k1-1 | L1 confirm, L2 refute, L3 confirm | J 106.856303 -> 106.021341 under the patch, flat unchanged; levels 0.7/0.8/1.0 do not close the gap | real, weakened(low) |
| D0-k2-1 | L1 confirm, L2 refute, L3 confirm | closed loop 1.2529 % at R8, 0.0 seeds-off, -0.1058 % at R4 | real, weakened(low) |
| D0-k3-1 | L1, L2, L3 refute | learned_min on a winter_cold cell: tail breach 0 -> 0.0533 K-steps without the credit | void/refuted, not filed |

Issues to file: 1 (`issues.jsonl`). D0-k1-1 and D0-k2-1 are grouped into it: one owning seam (the space multi-start start sets) and one fix.
