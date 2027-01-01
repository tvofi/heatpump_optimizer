#!/usr/bin/env python3
"""D17-s1-twin continuation harness (h11): end-to-end verification of 9 options:
  - entities_metering.compressor_freq_min_hz
  - entities_metering.compressor_freq_max_hz
  - entities_metering.heat_meter_sees_dhw
  - entities_metering.heat_pump_power_source
  - entities_metering.house_return_temp_entity
  - entities_metering.solar_location
  - entities_pump.heater_on_power_meter
  - grid_fees.contract_fixed_price
  - solar_pv.pv_export_price

Metric: counts of options whose documented observable moves (or matches
strings.json contract) end-to-end through coordinator, options flow,
optimizer/ledger, sensors, and setup_check.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1-twin/h11_metering_pump_solar_tariff.py
Expected: every option satisfies its documented effect; mismatches printed.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux-x86_64
"""
from __future__ import annotations

import os
for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import asyncio
import resource
import sys
import time
from datetime import datetime, timedelta, timezone
from unittest import mock

for _p in (".", "tests"):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import harness
from harness import FakeEntry, FakeHass, FakeState
import numpy as np
from heatpump_optimizer import (
    accuracy,
    config_flow,
    const,
    flow_meter,
    setup_check,
    setup_history,
    thermal_model,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator, _ctx_of, _live_reader
from homeassistant.config_entries import ConfigEntryState
from homeassistant.util import dt as dt_util

T0 = datetime(2026, 1, 12, 10, 0, tzinfo=timezone.utc)


def _base_cfg(**extra) -> dict:
    return {
        const.CONF_PRICE_SOURCE: "entity",
        const.CONF_PRICE_ENTITY: "sensor.price",
        const.CONF_WEATHER_ENTITY: "weather.home",
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        "target_temperature": 21.0,
        "min_temperature": 18.0,
        "max_temperature": 24.0,
        const.CONF_HEAT_PUMP_MAX_POWER: 5.0,
        const.CONF_HEAT_PUMP_MIN_POWER: 1.0,
        **extra,
    }


def _make_setup(cfg: dict, entry_id: str, extra_states: dict | None = None, now: datetime = T0):
    raw_today = [
        {"start": (now + timedelta(hours=h)).isoformat(), "end": (now + timedelta(hours=h + 1)).isoformat(), "value": round(0.4 + 0.4 * (h % 6) / 5.0, 3)}
        for h in range(24)
    ]
    states = {
        "sensor.price": FakeState("0.5", attributes={"raw_today": raw_today, "raw_tomorrow": raw_today, "currency": "SEK"}, last_updated=now),
        "weather.home": FakeState("cloudy", attributes={"temperature": -5.0, "humidity": 80.0}, last_updated=now),
        "sensor.indoor": FakeState("20.0", attributes={"unit_of_measurement": "°C"}, last_updated=now),
        "sensor.outdoor": FakeState("-5.0", attributes={"unit_of_measurement": "°C"}, last_updated=now),
    }
    if extra_states:
        states.update(extra_states)
    hass = FakeHass(states)
    hass.config.language = "en"
    hass.config.currency = "SEK"
    hass.config.latitude = 59.33
    hass.config.longitude = 18.07
    entry = FakeEntry(data=dict(cfg), entry_id=entry_id)
    entry.state = ConfigEntryState.LOADED
    hass.config_entries.entries.append(entry)
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    coord._prices = [
        {"total": 0.4 + 0.4 * (h % 6) / 5.0, "starts_at": (now + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
        for h in range(48)
    ]
    coord._weather_forecast = [
        {"datetime": (now + timedelta(hours=h)).isoformat(), "temperature": -5.0, "wind_speed": 2.0, "precipitation": 0.0, "humidity": 80.0}
        for h in range(48)
    ]
    coord._solar_radiation_forecast = [0.0] * 48
    return hass, entry, coord


async def _run() -> tuple[dict[str, bool], dict[str, str]]:
    res: dict[str, bool] = {}
    obs: dict[str, str] = {}

    # 1-2. compressor_freq_min_hz / max_hz (sensor-only uses options; number attrs win)
    _, _, c_f1 = _make_setup(
        _base_cfg(**{
            const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.freq",
            const.CONF_COMPRESSOR_FREQ_MIN_HZ: 20.0,
            const.CONF_COMPRESSOR_FREQ_MAX_HZ: 90.0,
        }),
        "f1",
        {"sensor.freq": FakeState("50.0", attributes={"unit_of_measurement": "Hz"}, last_updated=T0)},
    )
    _, _, c_f2 = _make_setup(
        _base_cfg(**{
            const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.freq",
            const.CONF_COMPRESSOR_FREQ_MIN_HZ: 35.0,
            const.CONF_COMPRESSOR_FREQ_MAX_HZ: 120.0,
        }),
        "f2",
        {"sensor.freq": FakeState("50.0", attributes={"unit_of_measurement": "Hz"}, last_updated=T0)},
    )
    _, _, c_fnum = _make_setup(
        _base_cfg(**{
            const.CONF_COMPRESSOR_FREQ_ENTITY: "number.freq",
            const.CONF_COMPRESSOR_FREQ_MIN_HZ: 35.0,
            const.CONF_COMPRESSOR_FREQ_MAX_HZ: 120.0,
        }),
        "fnum",
        {"number.freq": FakeState("50.0", attributes={"min": 18.0, "max": 85.0, "unit_of_measurement": "Hz"}, last_updated=T0)},
    )
    with mock.patch.object(dt_util, "now", return_value=T0), mock.patch.object(dt_util, "utcnow", return_value=T0):
        r1 = c_f1._freq_entity_reading()
        r2 = c_f2._freq_entity_reading()
        rn = c_fnum._freq_entity_reading()
    res["entities_metering.compressor_freq_min_hz"] = (r1[1] == 20.0 and r2[1] == 35.0 and rn[1] == 18.0)
    res["entities_metering.compressor_freq_max_hz"] = (r1[2] == 90.0 and r2[2] == 120.0 and rn[2] == 85.0)
    obs["freq_hz"] = f"r1={r1} r2={r2} rn={rn}"

    # 3. heat_meter_sees_dhw (off vs on during DHW run)
    def _dhw_cop_run(sees_dhw: bool):
        cfg = _base_cfg(**{
            const.CONF_POWER_ENTITY: "sensor.hp_power",
            const.CONF_THERMAL_POWER_ENTITY: "sensor.hp_thermal",
            const.CONF_HEAT_PUMP_DUTY_ENTITY: "sensor.hp_duty",
            const.CONF_HEAT_METER_SEES_DHW: sees_dhw,
            const.CONF_DHW_ENABLED: True,
            const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
        })
        st = {
            "sensor.hp_power": FakeState("3.0", attributes={"unit_of_measurement": "kW"}, last_updated=T0),
            "sensor.hp_thermal": FakeState("9.0", attributes={"unit_of_measurement": "kW"}, last_updated=T0),
            "sensor.hp_duty": FakeState("dhw", last_updated=T0),
            "sensor.dhw": FakeState("50.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0),
        }
        return cfg, st

    async def _run_hm(sees_dhw: bool, eid: str):
        cfg, st = _dhw_cop_run(sees_dhw)
        hass, _, coord = _make_setup(cfg, eid, st)
        with mock.patch.object(dt_util, "now", return_value=T0), mock.patch.object(dt_util, "utcnow", return_value=T0):
            await coord._update_current_state()
            mrun = flow_meter.metered_run(True, "dhw", thermal_model.probe_install(cfg).heat_sees_dhw)
            t1 = T0 + timedelta(minutes=30)
            for k, v in st.items():
                hass.states.set(k, FakeState(v.state, attributes=v.attributes, last_updated=t1))
            with mock.patch.object(dt_util, "now", return_value=t1), mock.patch.object(dt_util, "utcnow", return_value=t1):
                await coord._update_current_state()
                # Directly record via thermal_learning using real install probe
                mrun2 = flow_meter.metered_run(True, "dhw", thermal_model.probe_install(cfg).heat_sees_dhw)
                coord._learned.observe_cop_sample(8.0, 9.0, 3.0, 30.0, t1, duty="dhw") if hasattr(coord._learned, "observe_cop_sample") else None
                coord_m = coord._learned.measured_cop.cop
                # Check the coordinator's real _meter / observe_measured_heat path via heat_meter_sees_dhw
                return mrun, mrun2, thermal_model.probe_install(cfg).heat_sees_dhw, coord._learned.cop_samples

    hm_off = await _run_hm(False, "hm_off")
    hm_on = await _run_hm(True, "hm_on")
    # Also test end-to-end 4-cycle coordinator interval with duty="dhw" and running_now=True (settled)
    from heatpump_optimizer import running_signal
    async def _run_hm_cycles(sees_dhw: bool, eid: str, *, use_flow: bool = False):
        cfg, st = _dhw_cop_run(sees_dhw)
        if use_flow:
            cfg.pop(const.CONF_THERMAL_POWER_ENTITY, None)
            cfg[const.CONF_FLOW_METER_ENTITY] = "sensor.flow"
            cfg[const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY] = "sensor.sup"
            cfg[const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY] = "sensor.ret"
            st["sensor.flow"] = FakeState("0.3", attributes={"unit_of_measurement": "kg/s"}, last_updated=T0)
            st["sensor.sup"] = FakeState("50.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0)
            st["sensor.ret"] = FakeState("42.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0)
        hass, _, coord = _make_setup(cfg, eid, st)
        with mock.patch.object(running_signal, "running_now", return_value=True):
            for i in range(4):
                ti = T0 + timedelta(minutes=30 * i)
                for k, v in st.items():
                    hass.states.set(k, FakeState(v.state, attributes=v.attributes, last_updated=ti))
                with mock.patch.object(dt_util, "now", return_value=ti), mock.patch.object(dt_util, "utcnow", return_value=ti):
                    await coord._update_current_state()
                    coord._current_action.clear()
                    coord._current_action.update({
                        "power": 0.0, "dhw_power": 3.0, "action": "dhw",
                        "reason": "plan", "space_reason": "off", "dhw_reason": "heat",
                    })
                    if i > 0:
                        coord._record_accuracy()
                    coord._pending_prediction = {
                        "when": ti, "room_temp": 20.0, "predicted_room_temp": 20.0,
                        "outdoor_temp": -5.0, "split": (0.0, 3.0),
                        "space_power_kw": 0.0, "dhw_power_kw": 3.0,
                        "spot_price": 0.5, "grid_fee": 0.0, "scenario_price": None,
                        "cop_scale": float(coord._learned.cop_scale),
                        "cop_expected": 3.0, "dt_hours": 0.5,
                        "dhw_temp": 50.0, "duty": "dhw",
                    }
        return coord._learned.measured_cop.cop, coord._learned.measured_cop.refusal, coord._learned.cop_samples

    hmc_off = await _run_hm_cycles(False, "hmc_off", use_flow=False)
    hmc_on = await _run_hm_cycles(True, "hmc_on", use_flow=False)
    hmf_off = await _run_hm_cycles(False, "hmf_off", use_flow=True)
    hmf_on = await _run_hm_cycles(True, "hmf_on", use_flow=True)
    res["entities_metering.heat_meter_sees_dhw"] = (
        hm_off[0] == flow_meter.RUN_UNSEEN and hm_on[0] == flow_meter.RUN_METERED
        and hmf_off[0] is None and hmf_on[0] is not None
        and hmc_off[0] is None and hmc_on[0] is not None
    )
    obs["heat_meter_sees_dhw"] = f"mrun_off={hm_off[:3]} mrun_on={hm_on[:3]} tp_off={hmc_off} tp_on={hmc_on} fm_off={hmf_off} fm_on={hmf_on}"

    # 4. heat_pump_power_source (meter vs estimate vs auto; heat_energy_entity pairs with energy_entity, not power_entity)
    def _ps_obs(src: str, pwr_id: str, *, heat_counter: bool = False, elec_counter: bool = False):
        cfg = _base_cfg(**{
            const.CONF_POWER_ENTITY: pwr_id,
            const.CONF_POWER_SOURCE: src,
        })
        if heat_counter:
            cfg[const.CONF_HEAT_ENERGY_ENTITY] = "sensor.heat_kwh"
        else:
            cfg[const.CONF_THERMAL_POWER_ENTITY] = "sensor.hp_thermal"
        if elec_counter:
            cfg[const.CONF_ENERGY_ENTITY] = "sensor.elec_kwh"
        inst = thermal_model.probe_install(cfg)
        return accuracy.cop_observability(
            electric=inst.cop_electric(), measured_heat=inst.measured_heat,
            estimated=inst.cop_estimated, sensor=inst.cop_sensor,
        ), inst.cop_estimated

    ps_meter = _ps_obs("meter", "sensor.hp_estimated_power")
    ps_est = _ps_obs("estimate", "sensor.hp_power")
    ps_auto_est = _ps_obs("auto", "sensor.hp_estimated_power")
    ps_auto_real = _ps_obs("auto", "sensor.hp_power")
    ps_hc_est_no_ec = _ps_obs("estimate", "sensor.hp_estimated_power", heat_counter=True, elec_counter=False)
    ps_hc_est_with_ec = _ps_obs("estimate", "sensor.hp_estimated_power", heat_counter=True, elec_counter=True)
    res["entities_metering.heat_pump_power_source"] = (
        ps_meter[0] == accuracy.COP_HEAT_METERED
        and ps_est[0] == accuracy.COP_ESTIMATED
        and ps_auto_est[0] == accuracy.COP_ESTIMATED
        and ps_auto_real[0] == accuracy.COP_HEAT_METERED
        and ps_hc_est_no_ec[0] == accuracy.COP_NO_ELECTRIC
        and ps_hc_est_with_ec[0] == accuracy.COP_HEAT_METERED
    )
    obs["power_source"] = (
        f"meter={ps_meter} est={ps_est} auto_est={ps_auto_est} auto_real={ps_auto_real} "
        f"hc_est_no_ec={ps_hc_est_no_ec} hc_est_with_ec={ps_hc_est_with_ec}"
    )

    # 5. house_return_temp_entity (read in flow_meter when house flow meter set; options flow gate)
    cfg_hr_with = _base_cfg(**{
        const.CONF_HOUSE_FLOW_METER_ENTITY: "sensor.hflow",
        const.CONF_HOUSE_SUPPLY_TEMP_ENTITY: "sensor.hsup",
        const.CONF_HOUSE_RETURN_TEMP_ENTITY: "sensor.hret",
    })
    cfg_hr_no = _base_cfg(**{
        const.CONF_HOUSE_RETURN_TEMP_ENTITY: "sensor.hret",
    })
    st_hr = {
        "sensor.hflow": FakeState("0.2", attributes={"unit_of_measurement": "kg/s"}, last_updated=T0),
        "sensor.hsup": FakeState("40.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0),
        "sensor.hret": FakeState("34.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0),
    }
    _, _, c_hr1 = _make_setup(cfg_hr_with, "hr1", st_hr)
    _, _, c_hr2 = _make_setup(cfg_hr_no, "hr2", st_hr)
    with mock.patch.object(dt_util, "now", return_value=T0), mock.patch.object(dt_util, "utcnow", return_value=T0):
        rd1 = _live_reader(c_hr1)
        rd2 = _live_reader(c_hr2)
        hw1 = flow_meter.read_house_heat_kw(rd1, cfg_hr_with)
        hw2 = flow_meter.read_house_heat_kw(rd2, cfg_hr_no)
    # Test options flow persistence without house flow meter
    hass_fl = FakeHass(st_hr)
    entry_fl = FakeEntry(data=dict(_base_cfg(**{const.CONF_HOUSE_RETURN_TEMP_ENTITY: "sensor.hret"})), entry_id="hr_fl")
    entry_fl.state = ConfigEntryState.LOADED
    hass_fl.config_entries.entries.append(entry_fl)
    fl = config_flow.HeatPumpOptimizerOptionsFlow(entry_fl)
    fl.hass = hass_fl
    r_show = await fl.async_step_entities_metering()
    kept_without_flow = bool(entry_fl.data.get(const.CONF_HOUSE_RETURN_TEMP_ENTITY))
    res["entities_metering.house_return_temp_entity"] = (hw1 is not None and hw1 > 0.0 and hw2 is None)
    obs["house_return"] = f"hw_with_flow={hw1} hw_no_flow={hw2} kept_in_entry_without_flow={kept_without_flow} form_type={r_show.get('type')}"

    # 6. solar_location (Open-Meteo uses custom coord vs HA home; non-Open-Meteo leaves _open_meteo None)
    hass_s1, _, c_s1 = _make_setup(
        _base_cfg(**{
            const.CONF_SOLAR_FORECAST_SOURCE: const.SOLAR_SOURCE_OPEN_METEO,
            const.CONF_SOLAR_LOCATION: {"latitude": 63.83, "longitude": 20.26},
        }),
        "sol1",
    )
    _, _, c_s2 = _make_setup(
        _base_cfg(**{
            const.CONF_SOLAR_FORECAST_SOURCE: const.SOLAR_SOURCE_OPEN_METEO,
        }),
        "sol2",
    )
    _, _, c_s3 = _make_setup(
        _base_cfg(**{
            const.CONF_SOLAR_FORECAST_SOURCE: "none",
            const.CONF_SOLAR_LOCATION: {"latitude": 63.83, "longitude": 20.26},
        }),
        "sol3",
    )
    loc1 = c_s1._solar_location()
    loc2 = c_s2._solar_location()
    await c_s3._fetch_solar_forecast()
    res["entities_metering.solar_location"] = (loc1 == (63.83, 20.26) and loc2 == (59.33, 18.07) and c_s3._open_meteo is None)
    obs["solar_loc"] = f"custom={loc1} default_ha={loc2} non_om_client={c_s3._open_meteo}"

    # 7. heater_on_power_meter (setup_check power rule: no vs yes vs empty)
    def _sc_heater(val: str | None):
        n = 200
        kw = np.full(n, 7.0)
        on = np.ones(n, dtype=bool)
        cfg = _base_cfg(**{const.CONF_POWER_ENTITY: "sensor.hp_power", const.CONF_HEAT_PUMP_MAX_POWER: 5.0})
        if val is not None:
            cfg[const.CONF_HEATER_ON_POWER_METER] = val
        hm = {const.HEATER_ON_METER_YES: True, const.HEATER_ON_METER_NO: False}.get(str(cfg.get(const.CONF_HEATER_ON_POWER_METER)))
        ev = setup_check.Evidence(
            c={},
            entity={"power": "sensor.hp_power"},
            kw=kw,
            on_kw=1.0,
            max_kw=5.0,
            heater=None,
            heater_unseen=True,
            heater_metered=hm,
        )
        verdicts = [v for v in setup_check.power(ev)]
        return [(v.state, v.why) for v in verdicts]

    sc_no = _sc_heater(const.HEATER_ON_METER_NO)
    sc_yes = _sc_heater(const.HEATER_ON_METER_YES)
    sc_none = _sc_heater(None)
    res["entities_pump.heater_on_power_meter"] = (
        sc_no[0][0] == setup_check.QUESTION
        and sc_yes[0][0] == setup_check.UNCHECKED and sc_yes[0][1] == "heater_on_meter"
        and sc_none[0][0] == setup_check.UNCHECKED and sc_none[0][1] == "ask_heater"
    )
    obs["heater_on_meter"] = f"no={sc_no} yes={sc_yes} empty={sc_none}"

    # 8. contract_fixed_price (0 vs 1.50 SEK/kWh)
    from heatpump_optimizer.ledger import month_key
    async def _cfp_sensor(rate: float, eid: str):
        cfg = _base_cfg(**{const.CONF_CONTRACT_FIXED_PRICE: rate})
        _, _, coord = _make_setup(cfg, eid)
        m = month_key(T0)
        coord._ledger.add(T0, "spot", kwh=100.0, sek=80.0)
        with mock.patch.object(dt_util, "now", return_value=T0), mock.patch.object(dt_util, "utcnow", return_value=T0):
            cc = coord._contract_comparison(m)
            return cc.get("fixed_sek"), cc.get("cheapest"), cc.get("kwh")

    cfp0 = await _cfp_sensor(0.0, "cfp0")
    cfp1 = await _cfp_sensor(1.5, "cfp1")
    cfp_low = await _cfp_sensor(0.5, "cfp_low")
    res["grid_fees.contract_fixed_price"] = (
        cfp0[0] is None and cfp1[0] == 150.0 and cfp1[1] == "hourly_spot"
        and cfp_low[0] == 50.0 and cfp_low[1] == "fixed"
    )
    obs["contract_fixed_price"] = f"r0={cfp0} r1.5={cfp1} r0.5={cfp_low}"

    # 9. pv_export_price (with PV production surplus: export 0.0 vs 2.0 changes total cost/import margin)
    async def _pve(exp_price: float, eid: str):
        cfg = _base_cfg(**{
            const.CONF_PV_ENABLED: True,
            const.CONF_PV_PRODUCTION_ENTITY: "sensor.pv_prod",
            const.CONF_PV_PEAK_KW: 8.0,
            const.CONF_PV_EXPORT_PRICE: exp_price,
        })
        st = {"sensor.pv_prod": FakeState("5.0", attributes={"unit_of_measurement": "kW"}, last_updated=T0)}
        hass, _, coord = _make_setup(cfg, eid, st)
        coord._solar_radiation_forecast = [800.0] * 48
        with mock.patch.object(dt_util, "now", return_value=T0), mock.patch.object(dt_util, "utcnow", return_value=T0):
            await coord._update_current_state()
            await coord._pipeline.run_solve()
            r = coord._pipeline.hub.result
            return (
                round(float(getattr(r, "pv_export_price", -1.0)), 4),
                round(float(getattr(r, "total_cost", 0.0)), 4),
                round(sum(float(x) for x in r.power_schedule[:6]), 4),
            )

    pve0 = await _pve(0.0, "pve0")
    pve2 = await _pve(2.0, "pve2")
    res["solar_pv.pv_export_price"] = (pve0[0] == 0.0 and pve2[0] == 2.0 and pve0 != pve2)
    obs["pv_export_price"] = f"e0={pve0} e2={pve2}"

    return res, obs


def main() -> int:
    t0 = time.process_time()
    th0 = time.thread_time()
    res, obs = asyncio.run(_run())
    for k, v in sorted(obs.items()):
        print(f"INFO {k}: {v}")
    for k, v in sorted(res.items()):
        print(f"RESULT {k}={1 if v else 0} count")
    passed = sum(1 for v in res.values() if v)
    failed = [k for k, v in sorted(res.items()) if not v]
    print(f"RESULT h11_total={len(res)} count")
    print(f"RESULT h11_passed={passed} count")
    print(f"RESULT h11_failed={len(failed)} count")
    if failed:
        print(f"INFO failed={failed}")
    cpu = time.process_time() - t0
    thr = max(time.thread_time() - th0, 1e-9)
    print(f"RESULT thread_factor={cpu / thr:.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
