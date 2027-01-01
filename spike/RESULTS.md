# How the figures of `design.md` were made

Nothing here merges. `prototype.patch` applies to `c4e55564b1c1` (handoff-wip/r13-hotfix-block-floor), which holds main's three hotfixes.
The same code with its history: refs/heads/design/r13-timed-wish-wip.

1. Check out `c4e55564b1c1`, apply `prototype.patch`, copy this folder in.
2. The finders' files: `seats/D17-s3`, `seats/D8-s1`, `seats/D12-s3`, `seats/D16-s1` on refs/heads/handoff-wip/finder-r13-D17-s3, -D8-s1, -D12-s3, -D16-s1, each put at `dev/audit/rounds/round13/<dimension>/<seat>/`.
3. `PYTHONPATH=tests/hastub python3 spike/<script>.py`; each script names its own metric.

| script | answers |
|---|---|
| `D17/s3/h_findings.py F3`, `F4` | #5109, #5167 |
| `D8/s1/blocked_mode.py` | #5124 |
| `D12/s3/boost_unmetered.py` | #5277 |
| `D16/s1/boost_top.py` | #5102 |
| `spike/record.py` | #5100, #5110, a step back of the clock |
| `spike/end.py` | minutes a boost outlives its end |
| `spike/away.py` | the away switch: five modes, its end, the store move, restarts, the clock |
| `spike/cap.py` | the shared cap beside stopped hot water |
| `spike/move.py` | the one-time move of the away switch, with a failing save |
| `spike/floors.py` | the temperature at which a block lets go |
| `spike/null.py OUT.json` | every entity of 168 houses with no wish pressed; run on both trees and compare |

`null.py` runs the solver on its least budget, on both trees alike.
`adapter.py` (as `custom_components/heatpump_optimizer/spike_views.py`) gives the old names back over the record. With `tests-adapted.patch` (attribute reads get a default, one section clears the stubbed store) today's tests run on the prototype.
