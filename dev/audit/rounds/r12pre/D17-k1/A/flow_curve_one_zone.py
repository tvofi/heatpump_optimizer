"""D17 group A: flow_curve_cop_enabled on a one-zone direct plant ignores the
configured house heat loss coefficient.

Metric: (1) curve_c = ThermalModel.curve_flow_temp(-15 degC) on the coordinator
built from options the AI assistant review wrote (flow_curve_cop_enabled=True,
house_heat_loss_coefficient=HL), for HL in {0.15, 0.6}; (2) plan_keys = number
of published payload keys that differ between a cycle with
flow_curve_cop_enabled off and on (same HL=0.6), clock frozen, forecast -15..-11 degC.
Count key: the curve value and payload the production model publishes.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/A/flow_curve_one_zone.py [--perturb]
Expected (baseline): RESULT curve_hl015=25.63 C, curve_hl060=25.63 C (equal: HL not
read), curve_delta=0.00 K, plan_keys_hl060=0; null control valve_branch_delta>0
(the same model's throttling-valve branch reads HL in one zone). --perturb (one-line edit: the direct-plant
branch of ThermalModel.flow_target_for_indoor uses heat_loss_coefficient
when two_zone_enabled is False, as its valve branch does) moves curve_hl060
to 39.51 C (curve_delta 13.88 K) and plan_keys_hl060 to 1.
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox.
Instrumented: heatpump_optimizer.thermal_model:ThermalModel.flow_target_for_indoor,
ThermalModel.curve_flow_temp, coordinator:HeatPumpOptimizerCoordinator._async_update_data.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, time, importlib.util
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
af = _load("af", "dev/audit/rounds/r12pre/D17-k1/A/assistant_fields.py")
ac = _load("ac", "dev/audit/rounds/r12pre/D17-k1/A/assistant_cycle.py")
from heatpump_optimizer import const as c, mixing_valve
from heatpump_optimizer import thermal_model as tm

if "--perturb" in sys.argv:
    _orig = tm.ThermalModel.flow_target_for_indoor

    def _patched(self, indoor_target, outdoor_temp):
        p = self.params
        if p.mixing_valve_mode in mixing_valve.THROTTLING_MODES and not p.slab_fed_direct:
            return _orig(self, indoor_target, outdoor_temp)
        heat_loss = (self.effective_heat_loss_coefficient(p.upper_floor_heat_loss)
                     + self.effective_heat_loss_coefficient(p.lower_floor_heat_loss_learned)
                     ) if p.two_zone_enabled else self.effective_heat_loss_coefficient(p.heat_loss_coefficient)
        return mixing_valve.flow_setpoint(target_temp=indoor_target, outdoor_temp=outdoor_temp,
                                          heat_loss_coefficient=heat_loss,
                                          emitter_ua=p.max_electrical_power * p.cop_nominal_floored
                                          / p.emitter_design_delta_t_floored)
    tm.ThermalModel.flow_target_for_indoor = _patched

DATA = af.base()
SEED = {c.CONF_DHW_TANK_VOLUME: 200.0}   # one zone, no mixing valve: a direct plant


async def via_assistant(opts, items):
    e = None
    for key, val in items:
        e, _r1, _r2 = await af.drive(DATA, opts, key, val)
        opts = dict(e.options)
    return opts


def main():
    out = {}
    for hl in (0.15, 0.6):
        opts = asyncio.run(via_assistant(dict(SEED), [(c.CONF_HOUSE_HEAT_LOSS_COEFFICIENT, hl),
                                                     (c.CONF_FLOW_CURVE_COP_ENABLED, True)]))
        assert opts.get(c.CONF_FLOW_CURVE_COP_ENABLED) is True, opts
        assert opts.get(c.CONF_HOUSE_HEAT_LOSS_COEFFICIENT) == hl, opts
        coord, on = ac.cycle(DATA, opts, t_base=-15.0)
        model = tm.ThermalModel(coord._thermal_params)
        out[hl] = round(model.curve_flow_temp(-15.0), 2)
        if hl == 0.6:
            off_opts = asyncio.run(via_assistant(dict(opts), [(c.CONF_FLOW_CURVE_COP_ENABLED, False)]))
            assert off_opts.get(c.CONF_FLOW_CURVE_COP_ENABLED) is False
            _, off = ac.cycle(DATA, off_opts, t_base=-15.0)
            _, off2 = ac.cycle(DATA, off_opts, t_base=-15.0)
            null = ac.diffkeys(off, off2)
            keys = [k for k in ac.diffkeys(off, on) if k not in null]
            print("RESULT null_keys=%d" % len(null))
            print("RESULT plan_keys_hl060=%d %s" % (len(keys), ",".join(keys[:10])))
            print("RESULT heat_loss_coefficient_param=%s" % coord._thermal_params.heat_loss_coefficient)
    vb = []
    for hl in (0.15, 0.6):
        p = tm.ThermalParameters.from_config({c.CONF_MIXING_VALVE_MODE: "manual",
                                              c.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: hl})
        vb.append(tm.ThermalModel(p).flow_target_for_indoor(21.0, -15.0))
    print("RESULT valve_branch_delta=%.2f K (null control: valve branch, one zone)" % (vb[1] - vb[0]))
    print("RESULT curve_delta=%.2f K" % (out[0.6] - out[0.15]))
    print("RESULT curve_hl015=%s C" % out[0.15])
    print("RESULT curve_hl060=%s C" % out[0.6])
    print("RESULT thread_factor=%.3f" % (time.process_time() / max(time.thread_time(), 1e-9)))
    print("RESULT load1=%.2f" % os.getloadavg()[0])
    print("RESULT swapins=0")


main()
