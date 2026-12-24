# Judge: late-c plant leads

Head: 4623d0edbece451292d3d31bd79af3880a78a15b

## Lead 8 (D5-s4-16), `LayoutEditor.evaluate`: closed

Does not reproduce: **0 of 8154** "Closest" answers name a layout `apply_topology` refuses. With the baseline card it was 5586 of 8154.
Fixed by 238dd63f, which main and the judged head both contain.

- Near the slab shunt: 0 of 1644, against 1517 of 1644 with the baseline card.
- Perturbation: removing the evaluator's skip of unstorable entries moves 0 to 5586, so the harness is live.
- Finder's harness: "Closest: Separate slab shunt" at the baseline, "Closest: Valve on the radiators, slab fed direct" at the head.
- Storable means the real service schema and handler wrote the layout, not the catalog's own flag.
- Seam: plant-shape-F. Files: `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`, `custom_components/heatpump_optimizer/topology.py`, `custom_components/heatpump_optimizer/services.py`, `tests/card.mjs`.
- Limits: up to two toggled pipes per drawing; the existing check in `tests/card.mjs` was read, not run.
- The brief's source SHA 118d903a is not on origin; the lead was read at 6fc2a18a, the ref's tip.

Carry: dismissed: already fixed by 238dd63f

Rerun from the head's root: `PYTHONPATH=tests python3 harnesses/storable.py > cats.json`, then `node harnesses/closest.mjs <root> <card.js> cats.json [p]`.
