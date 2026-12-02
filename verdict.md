Design review: approve 37fdcb7a138c563999af7ab85395c2cd9ca2d25f

Group R11-OUTSIDE-COP-SOURCE (outside #4002, Markus8510). Round-2 delta review: `git diff 1a8fe6160ee1 37fdcb7a138c` (design.md only), read against base 9ad238f108, plus a check that every round-1 point is resolved.

Round-1 revise points:
1. Defrost (resolved). `CONF_COP_MAP_INCLUDES_DEFROST` defaults to on, and while a map is in force the derate is skipped in both `_cop_law` and `_batch_cop`. The derate keeps learning from the defrost flag and still appears in diagnostics, so turning the map off prices it again unchanged. The property is part of `CopMap.fingerprint`, so flipping it re-anchors the scale. Null control (6) moves only frosting-band cells, by the learned factor. Sound: the derate's measured estimator is duty-based (defrost.py:25), so skipping it rather than "learning it away" is the right fix.
2. Counter span (resolved). The span figure is `sum(cop_i x elec_kWh_i) / sum(elec_kWh_i)`, which is the sensor's heat over the span's electricity, the same kind of figure the counter integrates. Per-cycle folds stay `COP_REFUSED_SPAN_OPEN`, so there is one fold per span. Null control (5) checks out: (3x1 + 4x1 + 5x2) / 4 = 4.25, against 4.0 for an unweighted mean and 5.0 for the last reading, so each wrong rule moves the target. If the owner flips the rank, the change is still one branch and needs no accumulator.
3. DHW flag (resolved). `CONF_COP_SEES_DHW` defaults to `CONF_HEAT_METER_SEES_DHW`, so nothing moves while it is unset, and heat attribution (coordinator.py:1160) keeps reading `heat_sees_dhw` alone.
4. Lower supply floor (resolved). A passed tank and DHW water are floored at `cop_flow_reference_temp`, so D2-s2-01 is kept and the batch twin's `np.where(T_buf > ref, ...)` becomes `np.maximum(T_buf, ref)` with the same gating (`flow_carnot_eligible and cop_flow_carnot`). Curve flow and the no-flow case use the map's own rows, and #1067's one-sidedness is superseded only under a map. Null control (4), rows at 25 and 35 °C with the 25 row 20 % higher, separates the two rules where the nameplate law cannot.
Notes n6-n11 are carried verbatim with the colon grammar. The length is a note, not a block, and it hides no defect.

Notes for the fixer (new; the orchestrator appends them to the note):
- The class is `flow_lift.FlowCurveBias`, not `FlowBias`, and its `as_dict` is persisted under the store's `"flow_bias"` key. Keep the span accumulator out of `as_dict`/`from_dict`, so a sensor-off store stays byte-identical and a restart drops a partial span instead of folding it. Carry: R11-OUTSIDE-COP-SOURCE (item n12)
- The accumulator must reset at every span close, including the frozen-span early return (coordinator.py:1203-1210, which returns before `close.cop` folds) and a span `close_span` discards. Otherwise one span's readings leak into the next. Pin it with a frozen span followed by a clean one. Carry: R11-OUTSIDE-COP-SOURCE (item n13)
- Name each cycle's `elec_kWh_i` source. With a power entity it is the measured power times the cycle's dt. On a counter install without a power entity there is no per-cycle electrical figure, so use the electric counter's per-cycle delta or refuse the reading; never use commanded kW, which is the inference the sensor replaces. Add that install to `counter_sensor`. Carry: R11-OUTSIDE-COP-SOURCE (item n14)
- `flow_lift.py` is outside the roster file list (the note flags this). The orchestrator adds it before dispatch, along with any overlap edge it creates with in-flight groups. Carry: R11-OUTSIDE-COP-SOURCE (item n15)

The decisions the note routed to the owner (hold the edge below the outdoor axis; the sensor outranks a heat meter) stand as routed. The design works with either ruling.

Design review: approve 37fdcb7a138c563999af7ab85395c2cd9ca2d25f
