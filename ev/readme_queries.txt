=== live tests/README.md query outputs ===
ha_contract: [('homeassistant.data_entry_flow.FlowError', '#577'), ('homeassistant.exceptions.HomeAssistantError', '#577'), ('homeassistant.helpers.config_validation.string', '#577'), ('homeassistant.helpers.config_validation.boolean', '#577'), ('homeassistant.helpers.config_validation.positive_int', '#577'), ('homeassistant.helpers.config_validation.positive_float', '#577'), ('homeassistant.util.dt.as_local', '#577')]
golden: 50 6 57
=== gate_lock.py MACHINE_MEASURING ===
118:MACHINE_MEASURING = ("tests/stress.py", "tests/harness_headers.py")
1053:    MACHINE_MEASURING script is leased whatever the recordings say. And a name
1068:    if any(name in MACHINE_MEASURING for name in names):
