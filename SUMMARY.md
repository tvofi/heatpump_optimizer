STATUS: FINAL

# R12 pre-intake verifier, D8, lens 3 of 3 (V3: reach and class)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, detached worktrees. Input: refs/heads/r12pre/find/D8-k1 (4 findings), -k2 (2), -k3 (3); 9 findings, all examined. Security/privacy findings dropped: 0.
Every finding's harness, stated perturbation and null control were re-run; readings quoted per finding in verdicts.jsonl. All readings are counts (contention-immune); load1 0.46-1.54, thread_factor 1.00 where the harness prints it.
Real Home Assistant is not installed in this environment (`import homeassistant` -> ModuleNotFoundError): every real-HA reach statement is marked reasoned-from-code with citations unless it says executed.

| id | verdict | severity finder -> V3 | class finder -> V3 | V3 point |
|---|---|---|---|---|
| D8-k1-1 | confirm | low -> **high** | bug | the HA mechanism in the claim is wrong: the raise is not caught per listener; a listener probe shows a second solve inside the first half hour (empty room ring) raises at coordinator.py:6275 between begin_solve and the try, latching solve_gate.solving so no later cycle solves until reload. Seam rule misses the unfenced async_update_listeners call sites (coordinator.py:852, 6275, 6414, 8631; services.py:843) |
| D8-k1-2 | confirm | medium -> low | bug (hygiene weight) | DHW share is published index-aligned on the DHW schedule sensor (sum equals plan draw on 33/33 rows); no control path or card reads schedule[].power |
| D8-k1-3 | confirm | medium | bug | units are converted to m/s, threshold is real (~12 km/h); label-only but persisted into the energy ledger under reason:preheat_weather; constant rain >=1.4 mm/h crosses the same gate (not exercised by the harness); header's scale_delta=0 reads 28 |
| D8-k1-4 | confirm | low | hygiene | seam grep misses hybrid_source's 'unknown' option (hybrid_source.py:71,90), which lasts while its availability input is unreadable: 4 ENUM seams, not 3; sensor.py:1414 is a false hit |
| D8-k2-1 | confirm | low | bug -> hygiene | entity_ids differ by domain and the device page separates Controls/Diagnostic; collision visible in logbook/history; the only cross-platform duplicate in every string table |
| D8-k2-2 | confirm | low | bug -> hygiene | real HA suffixes _2 (no raise); fixed device name documented; UI rename available |
| D8-k3-1 | **refute** | medium -> low | bug -> design/hygiene | the measured state (feature configured before first registration) is unreachable: modbus_prefill.infer never yields the power meter, and power meter / capacity tariff are options-only (entities_metering is an options step); the four entities register disabled while the feature is off, so a dynamic default changes nothing. The real-HA phenomenon is "feature turned on in Options leaves the entity disabled" (integration writes no disabled_by), a broader claim hitting the siblings too |
| D8-k3-2 | confirm | low | bug | option-gated on every path incl. the start service; enabled, in Controls, permanently unavailable on the ordinary install with no HA-written marker |
| D8-k3-3 | confirm | low | hygiene | 0 graduated scripts confirmed independently (only golden.py crosses scenarios with setup, sensor-only, values); "no violation class is gated" overstated: tests/entities.py gates several on the ordinary install |

Totals: confirm 8, refute 1 (D8-k3-1, to the judge), void 0, unresolved 0. Severity disputes: D8-k1-1 (raise), D8-k1-2 (lower), D8-k3-1 (lower if kept). Class disputes: D8-k2-1, D8-k2-2, D8-k3-1.
