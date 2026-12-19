STATUS: FINAL
# D8 verifier, lens 2 of 3 (V2 independent: verifier.md steps 2 and 4), R12 pre-intake

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, detached worktrees per sub-seat.
Input: r12pre/find/D8-k1 (4 findings), D8-k2 (2), D8-k3 (3): 9 findings, all read.
Security/privacy findings dropped: 0.

Per finding: the finder's harness re-run at baseline and under its own perturbation (both
readings quoted in verdicts.jsonl), its null control checked, and an independent harness
with its own metric definition run at baseline and perturbed. Test-gap claims carry the
step-4 one-line production mutation and its outcome.

| id | verdict | severity vote | note |
|---|---|---|---|
| D8-k1-1 | confirm | medium (finder low) | trigger is a ring with zero rooms; HA 2025.12 async_update_listeners has no try/except, so later listeners miss the cycle |
| D8-k1-2 | confirm | low (finder medium) | 50/50 DHW steps in own harness; sensor diagnostic/deprecated, total reconstructible from DHW schedule sensor |
| D8-k1-3 | confirm | medium | label fires on windy steps, never ahead of a change; finder's perturbation detects but is not a correct fix (fails features.py:71550) |
| D8-k1-4 | confirm | low | HA stores the same STATE_UNKNOWN either way; perturbation misses second return at sensor.py:948 |
| D8-k2-1 | confirm | low | only cross-platform duplicate; fix must edit translations/en.json too, not only strings.json |
| D8-k2-2 | confirm | low | second entry allowed by the flow; own model 92 (all declared keys) vs finder 84 (constructed set), both -> 0 |
| D8-k3-1 | confirm | low (finder medium) | behaviour matches README rows 693,697-699 ('Disabled by default'); sibling-consistency gap |
| D8-k3-2 | confirm | low | README's disabled-list count may scope out buttons; judge to weigh |
| D8-k3-3 | refute | low | step 4: the mutation tried (MonthlyPeakSensor gate) is killed by tests/entities.py; round3 matrix misreport gates nothing |

Totals: confirm 8, refute 1, void 0.

Limits: Home Assistant core is not installed in the venv; HA behaviour was read from the
homeassistant 2025.12.0 wheel source (no dependencies), not run. Several full-suite runs
under mutation were cut at timeouts (stated per finding). load1 ranged 0.3-7.2 on a shared
4-core box; every number quoted is a count.
