STATUS: FINAL

# R12 pre-intake verifier, D16, lens 3 of 3 (V3: reach and class)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, detached worktree with each slice's harnesses overlaid at the paths their headers name. Input: refs/heads/r12pre/find/D16-k1 (3 findings), -k2 (11), -k3 (5); 19 findings, all examined. Security/privacy findings dropped: 0.
Every finding's harness, stated perturbation and null control were re-run; readings quoted per finding in `verdicts.jsonl`. All readings are counts or ratios (contention-immune); load1 0.02-1.10, thread_factor 1.000 where the harness prints it. Two readings re-taken a second time by the parent seat on a quiet box (load1 0.02): D16-k3-5 2/1/0 and D16-k2-8 +6.30/-0.44/-0.75, identical.
Real Home Assistant is not installed in this environment: every real-HA reach statement is reasoned from code (cited) and from the tree's own statements of HA behaviour (`inputs.py` `delivers_to`, `tests/ha_contract.py`), unless it says executed. Own harnesses (V3 independent probes) are under `harnesses/a1`, `a2`, `a3`; they import production from a baseline worktree root with `PYTHONPATH=tests/hastub`.
No finding carries a `seam_rule` field; each verdict row proposes one (`seam_rule`).

| id | verdict | severity finder -> V3 | class | V3 point |
|---|---|---|---|---|
| D16-k1-1 | confirm | high | bug | same mechanism as k3-1; sibling read from code: the Off-mode retry of a failed restore uses the same single `off_restore.async_cycle` call (coordinator.py:7621) and is skipped too |
| D16-k1-2 | confirm | medium | bug | cumsum float noise decides the leg at duty_legs.py:226 (6.666666666666668 vs ...664 by index); siblings :224, :225 compare the same cumsum-derived runs |
| D16-k1-3 | confirm | medium | bug | same mechanism as k3-4; candidate sibling pump_arbiter.py:2398 (space set-point consumer, no stale): own probe space_setpoint_not_baseline 1 -> 0 with stale=True, but whether 35 (FLOW_HOLD_C) or the captured 45 is the owed baseline is not established |
| D16-k2-1 | confirm | high | bug | reproduces; own 24-step run shows the 3.81 kW headline is front-loaded: 0.1 K-step entity converges to 2.72 kW (booked 2.5, +9%), 0.5 K-step stays 3.56; floor level re-anchors at every restart; option off is worse (4.0), so no workaround |
| D16-k2-2 | confirm | medium | bug | mechanism text imprecise and the proposed fix insufficient: an absolute stop bound removes restarts in 2 of 12 supply cells only; stops by margin remain (6-11 starts) |
| D16-k2-3 | confirm | medium | bug | bounded to one solve interval (drop_unstartable repairs at the next solve); two real routes named |
| D16-k2-4 | confirm | medium | bug | one phenomenon with k2-5 and k2-6: a step-derived target that did not land is not owed to the minute tick |
| D16-k2-5 | confirm | low | bug | legionella follower is an unnamed fourth tail writer (failure handling not checked) |
| D16-k2-6 | confirm | medium | bug | fault-free, ordinary operation; only call site dropping the answer is coordinator.py:6052 |
| D16-k2-7 | confirm | low | bug | harness undercounts: own cold-cycle variant writes step k-1 on 5 channels (5 -> 0 under the finder's perturbation), each at most 60 s |
| D16-k2-8 | confirm | medium | bug | own nonlinear-pump model gives +9.23% (max +34.4%); advisor at coordinator.py:10612 publishes the same recommend (D8 sibling) |
| D16-k2-9 | confirm | medium | bug | measuring from now refuses even an exact 10.0 min leg; sibling: same test for the heating leg (duty_switch.py:733-734) |
| D16-k2-10 | confirm | low | bug | shares the idle-row tank set-point with k2-11 |
| D16-k2-11 | confirm | medium | bug | sibling: the idle row before an ordinary switch-off leaves the configured tank set-point (k2-10's modbus_after_partial arm) |
| D16-k3-1 | confirm | high | bug | wider in real HA: after a steady ConfigEntryAuthFailed HA stops scheduling (the stub omits `_schedule_refresh`), so a hand-back in the cycle's except never fires; needs a time-driven seam |
| D16-k3-2 | confirm | high | bug | HA-skips-unavailable premise is what production's own `delivers_to` states and its forward writes already guard; only restore/release paths ignore it |
| D16-k3-3 | confirm | medium | bug | no third give-up latch found |
| D16-k3-4 | confirm | medium | bug | merge with k1-3 |
| D16-k3-5 | confirm | low | bug | only disinfection.py reads a cached `_readings` its own write leaves stale |

Totals: confirm 19, refute 0, void 0, unresolved 0. Severity disputes: none. Class disputes: none (all bug).
Duplicates for the judge: k1-1 = k3-1; k1-3 = k3-4; k2-4/k2-5/k2-6 one phenomenon (k2-5 and k2-6 one fix site, the step_pending contract); k2-10/k2-11 share the idle-row tank set-point; k2-1/k2-2 one seam (feedback authority vs restarts). k1-2 and k2-9 are the same both row but different mechanisms (not duplicates).
Fix-scope warnings carried in the rows: k3-1 (cycle-side fix misses the auth-failure spell), k2-2 (gap-sign fix covers 2 of 12 supply cells), k2-7 (5 channels, not 2), k2-1 (steady-state deviation smaller than the headline; the property must be judged over horizon and entity step).
Neighbour leads (no verdict effect): D12 for k2-1, k2-2, k2-8 (one configuration level each); D8 for k2-8's advisor publish.
