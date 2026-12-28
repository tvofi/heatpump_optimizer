PR: #batch-q-ag-r4
Head: dd6b2a7e02f77d6880abee4ad49caf75780fc0e9
Main: b1664ef07e3fa44f15db86339a46a1a063e71bfd
Status: FAIL
Checks: setup_check,config_flow_steps,features_inputs,doc_claims,structure,closure,guard_pins,entities
Gate-Status: FAIL
Gate-Checks: setup_check, config_flow_steps, features_inputs, doc_claims, structure, closure, guard_pins, entities
Failed-Checks: entities

## Stand-In CI Receipt (`r12-post1500-w2-ci-batch-q-ag-r4`)

- Ref: `refs/heads/handoff/r12-batch-q-ag-r4` at `dd6b2a7e02f77d6880abee4ad49caf75780fc0e9`
- Base: `origin/main` at `b1664ef07e3fa44f15db86339a46a1a063e71bfd` (merge-base `4b559714ef6ed1d2aa1876036241ed89a947bfb3`)

## Verbatim Check Results

| Check | Command | Exit Code | Verbatim Tally | Log |
|---|---|---|---|---|
| `setup_check` | `PYTHONPATH=tests/hastub python3 tests/setup_check.py` | `0` | `ALL 302 SETUP CHECK CHECKS PASSED` | `logs/setup_check.log` |
| `config_flow_steps` | `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` | `0` | `ALL 1339 checks PASSED` | `logs/config_flow_steps.log` |
| `features_inputs` | `PYTHONPATH=tests/hastub python3 tests/features_inputs.py` | `0` | `ALL 370 FEATURE CHECKS (inputs) PASSED` | `logs/features_inputs.log` |
| `doc_claims` | `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` | `0` | `ALL 492 checks PASSED` | `logs/doc_claims.log` |
| `structure` | `PYTHONPATH=tests/hastub python3 tests/structure.py` | `0` | `STRUCTURE RATCHET PASSED` (25 ratchet checks `ok`) | `logs/structure.log` |
| `closure` | `python3 tests/closure.py no-copies` | `0` | `closure: no test file defines a symbol production also defines` | `logs/closure.log` |
| `guard_pins` | `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` | `0` | `ALL 668 GUARD PIN CHECKS PASSED` | `logs/guard_pins.log` |
| `entities` | `PYTHONPATH=tests/hastub python3 tests/entities.py` | `1` | `16 of 3486 ENTITY CHECKS FAILED` | `logs/entities.log` |

- Totals: 7 of 8 commands passed (`302 + 1339 + 370 + 492 + 25 + 1 + 668 = 3197` checks passed across passing scripts); 1 failed (`entities`: `16 of 3486 ENTITY CHECKS FAILED`, `3470` passed).

## Failing Check Details (`entities.py`)

- `de: referenced UI items use rendered de.json labels (D6-k3-2, D6-s6-10, D6-s6-83)`
- `the menus in strings.json (init and every submenu) match the flow, in order` (`menu_overview_setup`: `['setup_overview', 'quick_setup', 'modbus_prefill', 'assistant', 'all_settings', 'back', 'setup_check']`)
- `the da menus carry the same keys, in order, as strings.json` (`['menu_overview_setup']`)
- `the de menus carry the same keys, in order, as strings.json` (`['menu_overview_setup']`)
- `the fi menus carry the same keys, in order, as strings.json` (`['menu_overview_setup']`)
- `the nb menus carry the same keys, in order, as strings.json` (`['menu_overview_setup']`)
- `the sv menus carry the same keys, in order, as strings.json` (`['menu_overview_setup']`)
- `and still covers every python file of the integration` (`missing ['custom_components/heatpump_optimizer/setup_check.py', 'custom_components/heatpump_optimizer/setup_history.py', 'custom_components/heatpump_optimizer/setup_page.py']`)
- `the deployment-shape lane's closure is the whole tracked package, so any production diff selects it (#1218)` (`closure reaches 171/174 production files and covers the tree's 152 package modules (False)`)
- `and that commit is reachable from HEAD` (`updated-for: 2a16b5437bd0654ea5448c16c8af82af3ab7ed5e is not an ancestor of HEAD`)
- `and reachable from origin/main, so a squash cannot orphan it` (`updated-for: 2a16b5437bd0654ea5448c16c8af82af3ab7ed5e is not an ancestor of origin/main`)
- `no mutant the operators generate over the package fails to parse (D3-s3-01)` (`1 of 12853 unparseable: ['custom_components/heatpump_optimizer/valve_store.py:303 GUARD_OFF: elif False):']`)
- `the unpinned total may only fall: the recorded cap holds at this head and refuses growth` (`1220 unpinned site(s) against max_unpinned_sites=779: pin or triage the excess`)
- `one script run past the every-script-once budget turns the CI ratchet red, and the budget is that count` (`budget 76, every-script-once count 78`)
- `P10: an away override's recovery estimate simulates the ramp in the process worker, never on the loop (D14-s1-01)`
- `null control (laundering): the manifest has its own budget-raise-gate SCHEMA entry, ...` (`tests/features_frozen_budgets.json`)
