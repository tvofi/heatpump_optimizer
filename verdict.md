Design review: approve b14475995a9b426ce908e9535a9007990b3fdd11

Group R11-D12-clamped-caps, round 2: design.md at b14475995a (one file), judged against 0718b3c629e8; code read there. Delta review against 8bf47ddd (verdict 632c90fd); no full re-review, since 632c90fd's steps 1, 4, 5 and 6 passed and the delta changes only what is checked below. Nothing rerun: there is no code, so vacuous_probe has no diff to read and was not run.

Revise points of 632c90fd:
1. class-open (D12 axes): resolved. Matrix (B) gives one stated row with base | spike figures for each axis the owner order lists: mixing valve V1-V4 (throttling, valve + buffer, the no-cap repair row V3, null V4), buffer B1, two-zone Z1, secondary heat X1, optional sensors S1 (absent = C0), emitters E1, combi store K1, DHW absent P2 and Matrix A, partial window P1. Cooling and control surface are marked unreachable with the code reason (`no_cooling_circuit` is read only by supply_hold.py after the plan; the control surface reaches the change only through `levels_clamped`, which Matrix A covers).
2. product-tradeoff-regression (unstated consequences): resolved. "Consequences of the ruling" (a)-(c) states the force-on pin zeroing (dhw_planner.py:1274-1281), the anti-legionella move or no placement, and the pin-safety loop never freeing those steps, each as a consequence of the ceiling ruling and with any source of cap. Rows L1/L0 and F1 back them. F1 at coordinator level cannot show (a) (the pin ships 0 kWh at base with no cap); the note moves the test to optimizer level with the cap at p_min as control, and does not carry the unverified coordinator-level observation.

Delta beyond the points, checked:
- Step 1/2: call 2 in `_tighten_buffer_caps` (optimizer.py:5248; the repair loop at :5313 is reached from :4803 after the solve) is a fourth cap source the call-1 predicate cannot see, as the note says: `power_caps[i] = new_cap` is written after `optimize` has read the caps. Same owner (HeatPumpOptimizer), no new write path into another module's state. The new behaviour (V3, no configured cap) is the finding's class, a per-step cap under p_min on a clamped install, and the note says why it must move. Caps only fall, so the repair loop still terminates.
- Step 3: the sibling list now includes the buffer repair as reached, not unreached.
- Step 4: V3's null V4 (40 °C buffer, no repaired cap under p_min) is byte-identical; mutation target "drop call 2 → V3 fails". The note says a golden with a throttling valve on a clamped install could move and makes the fixer run the goldens first and claim or stop under claim-files.md.
- Step 6: still optimizer.py + runs.py + tests + docs; within M.

Notes for the fixer (not revise points):
- Carry: R11-D12-clamped-caps (item hybrid-serial): design/r11-outside-hybrid-source (4f7c96badd) edits the simulate call inside `_tighten_buffer_caps` (its invariant vii); call 2 edits the same function's cap comparison. They are separate lines in one owner, but re-run V1-V4 and the harness after whichever of the two merges second, as for R11-OUTSIDE-START-APPROACH.
- Carry: R11-D12-clamped-caps (item wallclock): the figures depend on the wall clock (66 vs 72 over at base). Assert base > 0 and head = 0 with a pinned `now` in tests/features.py, never a literal from this note.
- Carry: R11-D12-clamped-caps (item f1-coordinator): if the fixer measures the coordinator-level pin drop (F-note) without the `_manual_pins` injection and it reproduces, it is a separate defect outside this group; route it by finding-propagation.md, do not fix it here.

Token count: not reported by this harness.
