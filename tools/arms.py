"""arms.py <base tree> <out dir>: one scratch tree per removal arm. Each edit names the exact text it replaces and must match exactly once."""
import pathlib, shutil, subprocess, sys
base, out = map(pathlib.Path, sys.argv[1:3]); P = "custom_components/heatpump_optimizer/"
TM, VS, ZP = "thermal_model.py", "valve_store.py", "zone_physics.py"
ARMS = {
 "skipcert": [  # the certificate that skips the emitter law: always ask the law
  (TM, "if peak[i] > sure * (ceiling_c - max(T_slab.max(), T_upper.max())):", "if True:"),
  (TM, "if not throttled and peak[i] > sure * (ceiling_c - T_slab.max()):", "if not throttled:"),
  (VS, "    if pump_heat_kw <= limits[2] * (limits[1] - (upper_c if upper_c > slab_c else slab_c)):\n        return 0.0, 0.0\n", ""),
  (ZP, "    if pump_kw.max() > sure * (ceiling - node.max()):", "    if True:")],
 "directlaw": [(VS, "    return over * (over > 0.0)\n", "    return over * 0.0\n")],
 "tanklaw": [(TM, "        tank_law = (p.pump_max_outlet_c is None and not p.cop_partload_derate\n                    and charging_outlet_c(0.0, p.charge_offset_dhw_k) == 0.0)\n", "        tank_law = False\n")],
 "outlet": [(VS, "    if p.pump_max_outlet_c is not None:\n        kept_kw", "    if False:\n        kept_kw"), (TM, "    if ceiling is None or not heat_kw > 0.0:", "    if True:")],
 "coupling": [(VS, "    if q_x is not None:\n        return (\n            (thermal_power - q_rad - q_floor - q_buf_loss + wood_draw - q_x)", "    if False:\n        return (\n            (thermal_power - q_rad - q_floor - q_buf_loss + wood_draw - q_x)")],
 "curve2z": [  # the slab-in-series weighted two-zone curve: use the plain sum the direct slab takes
  (VS, "    elif p.slab_fed_direct:\n        heat_loss_coefficient += lower", "    elif True:\n        heat_loss_coefficient += lower")],
 "combifloor": [(TM, "exo_sub = exo_i if exo_i >= 0.0 else combi_net_floored_kw(store, T_buf, exo_i, dt)", "exo_sub = exo_i")],
 "planted": [(VS, "    room = ceiling_c - temp\n", "    room = ceiling_c - temp\n    if ua > 0.0 and ceiling_c == 55.0:\n        room = 55.0 - temp\n")],
 "beside": [  # the other leg's draw in the same step no longer sets the part-load level
  (TM, "electrical_power if level_kw is None else level_kw)\n    return cop_law", "electrical_power)\n    return cop_law"),
  (TM, "partload_factor(params, electrical_power + beside_kw)", "partload_factor(params, electrical_power)"),
  (TM, "((edge - beside_kw) * hours for edge in", "(edge * hours for edge in"),
  (TM, "level = power_schedule if weather.dhw_power_kw is None else power_schedule + weather.dhw_power_kw", "level = power_schedule"),
  (TM, "level = power_arr if weather.dhw_power_kw is None else power_arr + weather.dhw_power_kw", "level = power_arr")],
 "copfloor": [  # the resistive floor inside the per-COP conversions
  (TM, "(factor if cop is None else cop_law.derated_factor(cop, factor))", "factor"),
  (TM, "    if cop is not None:\n        power = np.where(np.asarray(cop) >= 1.0, np.minimum(power, h * cop), power)\n", "")],
 "combipair": [  # the combi draw floor in the scalar and the batch step together
  (TM, "exo_sub = exo_i if exo_i >= 0.0 else combi_net_floored_kw(store, T_buf, exo_i, dt)", "exo_sub = exo_i")],
 "eps10": [(TM, "    return cop_law.derated_cop(cop, factor) * electrical_power\n", "    return cop_law.derated_cop(cop, factor) * electrical_power * (1.0 + 1e-10)\n"), (TM, "        return cop * electrical_power\n    if factor is None:", "        return cop * electrical_power * (1.0 + 1e-10)\n    if factor is None:")],
 "eps9": [(TM, "    return cop_law.derated_cop(cop, factor) * electrical_power\n", "    return cop_law.derated_cop(cop, factor) * electrical_power * (1.0 - 1e-9)\n"), (TM, "        return cop * electrical_power\n    if factor is None:", "        return cop * electrical_power * (1.0 - 1e-9)\n    if factor is None:")],
 "deadtests": [
  (TM, "    return {const.CONF_DHW_ENABLED: True} if dhw_enabled_from_config({k: v for k, v in merged.items() if k != const.CONF_DHW_ENABLED}) else {}\n", "    return {const.CONF_DHW_ENABLED: True}\n"),
  (TM, "declared_modulation(cfg) is True or cap.fully_metered() or cap.can_duty_cycle()", "declared_modulation(cfg) is True or cap.can_duty_cycle()")],
}
only = sys.argv[3:]
for name, edits in ARMS.items():
    if only and name not in only: continue
    d = out / name; shutil.rmtree(d, ignore_errors=True); shutil.copytree(base, d, ignore=shutil.ignore_patterns(".git", "__pycache__"))
    for f, a, b in edits:
        s = (d / P / f).read_text(); n = s.count(a)
        if n != 1: print("ARM", name, "EDIT MATCHES", n, "TIMES:", a[:70]); continue
        (d / P / f).write_text(s.replace(a, b))
    print("ARM", name, "edits", len(edits))
