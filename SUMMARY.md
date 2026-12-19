STATUS: FINAL

# D17 slice 1 of 3 (seat s1: kinds `option`, `options-step`) at 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674

Enumerators (run from the baseline root):
- `python3 tools/audit/enumerate.py d17-features --kind option` -> 209 lines
- `python3 tools/audit/enumerate.py d17-features --kind options-step` -> 39 lines

Slice rule: scopes.json gives D17 seats [s1,s2,s3]; slice 1 owns index 0 = s1 (axis option, options-step). universe=248.

Items were split across five finder sub-seats by options step (groups A-E); each group file under `groups/` lists every item with its verdict.

| group | universe | examined | findings |
|---|---|---|---|
| A | 68 | 68 | 2 |
| B | 47 | 47 | 4 |
| C | 30 | 30 | 3 |
| D | 47 | 47 | 3 |
| E | 56 | 56 | 4 |

**universe=248 examined=248**; findings: 16; non-findings examined: see groups/*.md

DX0-owner-only matters kept off-ref: 0

## Coverage gaps

- Group E (depth, items counted examined): `thermal_model.heat_pump_cop_map_includes_defrost` checked to the COP law in force, not to the defrost exclusion inside the solve; `options-step hot_water` checked to the model's demand windows, not to the plan's tank-heating timing; `factory_reset.scope` = both not run separately (union of the two scopes run).
- Group B (depth, items counted examined): defrost energy accounting, the fault alarm discarding a duty-switch measurement, and the 200-row fault retention cap were read, not driven.
- No item of the 248 is `not_reached`. Leads for other seats (D0, D2, D3, D5, D6, D10, D12, D16) are listed per group in `groups/*.md`; none is a finding.
- Each harness runs from the baseline root as `PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/<G>/<file>.py [--perturb|--fix|...]`; this ref carries them under the same path. One harness per group (A1, B1, C1, D1, E4) was re-run by the slice seat in both readings and moved as reported.

