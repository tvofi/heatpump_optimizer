Question: the brief's repair (load const.py by file path, keep tools/audit/enumerate.py stdlib-only, add no requirement to the job) cannot make `python3 -I tools/audit/enumerate.py --self-test` pass in a bare interpreter. Which design does the dispatcher or owner want for d12-installs's self-test?

Seat: fixer-r11-docs-supported-installs, PR #4132, base 9ce0619f9e7e13c439eec018dfe37e37c2618e32. No code change was pushed.

Why the prescribed repair is not enough: the d12-installs universe evaluates production gates by design (dev/audit/config/supported_installs.json), not only const.py keys. The symbols it calls are config_flow._power_switch, config_flow._water_space_setpoint, sensor.valve_throttling, thermal_model.*, and wood_fuel.*. config_flow imports aiohttp and voluptuous at module level, sensor imports the HA stub, and thermal_model imports numpy. The governance job's python3 has none of these (the regret oracle installs its own interpreter, with update-environment false).

Refusing command at 9ce0619f, bare interpreter (/usr/bin/python3 -I, no voluptuous):
  python3 -I tools/audit/enumerate.py --self-test   -> rc=1
    File "tests/hastub/homeassistant/config_entries.py", line 47, in <module>
      import voluptuous as vol
  ModuleNotFoundError: No module named 'voluptuous'

The same command with the prescribed repair tried locally (si_production registers a bare `heatpump_optimizer` package module with __path__, so the package __init__ never runs; const loads without it):
    File "tools/audit/enumerate.py", line 637, in si_symbol
      raise Refuse(f"{INSTALLS}: no production symbol {dotted}: {e}")
  Refuse: dev/audit/config/supported_installs.json: no production symbol config_flow._power_switch: No module named 'aiohttp'
After aiohttp it would fail on voluptuous (config_flow line 12), and in CI on numpy (thermal_model line 41).

Options, each outside this repair's "every other part stays as it is":
  (a) Run enumerate.py --self-test (or only its si arms) in the step on an interpreter that has the pinned tests/requirements-ci.txt stack, as the regret oracle does. The brief forbids this ("NEVER add ... any requirement to the job").
  (b) Move the d12-installs live and si self-test arms out of enumerate.py --self-test into tests/doc_claims.py, which already imports the package in the test venv. This also changes the "every universe has a planted arm" arm.
  (c) Re-express every gate the registry uses as a stdlib reading (AST or const values) instead of a production call. This is a redesign of R1, which derives the table from production behaviour.
A skip when imports fail is not offered, because it would make the arm vacuous.
