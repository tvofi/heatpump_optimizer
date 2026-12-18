Hand mutants, each in a git-archive copy of 7168fb476b884b896f894af261c9e7ad36d089f6, PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py unless noted (head: ALL 996 checks PASSED):
m1 settings_index.back_step: parent_menu(flow, nodes, None) (Back ignores the menu it was picked on) -> 1 of 996 FAILED
m2 settings_index._trail: loop stops after the first menu -> 1 of 996 FAILED
m3 assistant_flow.transport_errors: field = "base" always -> tests/assistant.py 6 of 164 FAILED
m4 heat_curve row _HEATING -> _SENSORS -> 3 FAIL (incl. "the heat curve page saves its MQTT wiring")
m5 _save_or_menu returns async_step_init() always -> 57 of 996 FAILED
m6 parent_of returns INIT_STEP always -> 59 FAIL
m7 factory_reset unconfirmed -> async_step_init() -> config_flow_steps ALL PASSED (survives there); tests/features.py FAIL "the options step shows the scope and the confirmation; unconfirmed, nothing changes (null control)" (killed)
m8 setup_overview submit -> async_step_init() -> 1 of 996 FAILED
m9 quick_setup untouched -> async_step_init() -> 1 of 996 FAILED
m10 building_preset row _HEATING -> _SENSORS -> 2 FAIL ("enabling the preset derives physics from the answers", ...)
m11 entities_pump row _SENSORS -> _HEATING -> 1 FAIL ("five fault-text entities are refused ...")
m12 rooms row _COMFORT -> _SENSORS -> 2 FAIL ("a submitted list saves as the list", ...)
