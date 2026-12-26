import shutil
src = "td2/custom_components/heatpump_optimizer/coordinator.py"
t = open(src).read()
first = "            self.async_update_listeners()\n"
second = "            # One clock reading for the whole solve."
assert t.count(first + second) == 1
PLANTS = {
    "tp1": "await _await_off_loop(self.hass, _zz_planted, ctx._thermal_params, 1)",
    "tp2": "await _await_process(self.hass, _zz_planted, ctx._thermal_params, 2)",
    "tp3": "await self.hass.async_add_executor_job(_zz_planted, ctx._current_state, 3)",
}
for d, line in PLANTS.items():
    shutil.copytree("td2", d, dirs_exist_ok=True)
    u = t.replace(first + second, first + "            " + line + "\n" + second)
    u += "\n\ndef _zz_planted(params, n):\n    params.charge_offset_space_k = n\n"
    open(src.replace("td2", d, 1), "w").write(u)
