INCOMPLETE

# build-r13-ha-deps-pr3: checkpoint 1

Base: fb51262cbe joined with main d04c3bef18 (v12.0.0). Python 3.14.7, mypy 2.4.1, homeassistant 2026.12.4, stubs package absent.

1. mypy --strict without the stubs: 62 errors in 10 files, 159 files checked (below the 100 stop line). Listing: mypy-before.txt.

```
     36 [arg-type]
      1 [assignment]
      7 [attr-defined]
      3 [misc]
      2 [operator]
      7 [return-value]
      6 [union-attr]
     20 custom_components/heatpump_optimizer/services.py
     13 custom_components/heatpump_optimizer/config_flow.py
      9 custom_components/heatpump_optimizer/repairs.py
      9 custom_components/heatpump_optimizer/coordinator.py
      4 custom_components/heatpump_optimizer/assistant_flow.py
      3 custom_components/heatpump_optimizer/sensor.py
      1 custom_components/heatpump_optimizer/store.py
      1 custom_components/heatpump_optimizer/entity.py
      1 custom_components/heatpump_optimizer/button.py
      1 custom_components/heatpump_optimizer/binary_sensor.py
```
2. The locked homeassistant 2026.12.4 ships py.typed: yes.
3. Live places that name the package (git grep, records under dev/ left out): .github/dependabot.yml, .github/workflows/tests.yml, tests/entities.py, tests/requirements-typing.txt, tests/run.sh, tests/typing_budgets.json, tests/typing_ruler.py, tools/audit/seat/cloud-setup.sh, and the triage tests/mutation_ledger/survivor_triage/payload.py/@module.GUARD_OFF.e1433e05.json.
