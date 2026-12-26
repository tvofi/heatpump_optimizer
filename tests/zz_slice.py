from __future__ import annotations
import asyncio as _asyncio
import json
import sys
from dataclasses import replace
from datetime import datetime, timedelta
from types import SimpleNamespace
import numpy as np
from homeassistant.util import dt as _sa_dt
from harness import FakeEntry as _DsFakeEntry, FakeHass, FakeState, Results, UTC, with_rows
from plants import _run_supply  # noqa: E402
from profiles import house as _un_house, prices as _un_prices, solve_inputs, weather as _un_weather
from heatpump_optimizer import boost as boost_mod
from heatpump_optimizer import duty_legs as _ds_legs
from heatpump_optimizer import duty_switch as _ds_mod
from heatpump_optimizer import frost_hold as _ml_frost_hold
from heatpump_optimizer import optimizer as _dsp_om
from heatpump_optimizer import pump_arbiter as _sa_pa
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
from heatpump_optimizer import running_signal as _ds_rs
from heatpump_optimizer.entry_config import EntryConfig as _DsConfig
from heatpump_optimizer.freq_control import FREQ_MIN_SAMPLES
from heatpump_optimizer.optimizer import HeatPumpOptimizer as _DspOpt, OptimizationConfig as _DspCfg
from heatpump_optimizer.thermal_model import ThermalModel as _DspTM, ThermalParameters as _DspTP, ThermalState as _UnState
R = Results("Feature modules: the plan seam")
from dataclasses import replace as _br_replace
from heatpump_optimizer import away as _br_away
from heatpump_optimizer import const as _br_const
from heatpump_optimizer import coordinator as _br_co
from heatpump_optimizer import zone_learning as _br_zl
from heatpump_optimizer.optimizer import OptimizationConfig as _BrConfig
from homeassistant.util import dt as _fh_dt
from plants import (  # the shared fixture plants, not local copies
    _BrSwap,
    _R9F13_NOW,
    _br_answer,
    _br_at_noon,
    _br_coord,
    _br_min,
    _br_probe,
    _br_start,
    _br_tables,
    _br_two,
    _r9f13_make,
)
import numpy as _br_np
from heatpump_optimizer import tariff as _bd_tariff
from plants import _BrSwap, _R9F13_NOW, _br_at_noon  # noqa: E402
from heatpump_optimizer import const as _bb_const  # noqa: E402
from heatpump_optimizer import early_cutoff as _bb_cut  # noqa: E402
from dataclasses import replace as _br_replace
import numpy as _br_np
from heatpump_optimizer import away as _bd_leave
from heatpump_optimizer import heat_curve as _bd_curve
from heatpump_optimizer import lockstep as _bd_lanes
from heatpump_optimizer import off_restore as _bd_kept
from heatpump_optimizer import plan_rows as _bd_plan
from heatpump_optimizer import room_history as _bd_history
from heatpump_optimizer import sensor as _bd_sensor
from heatpump_optimizer import sysid as _bd_sysid
from heatpump_optimizer import thermal_model as _bd_tm
from heatpump_optimizer import zone_solver as _bd_zs
from heatpump_optimizer.optimizer import OptimizationConfig as _BrConfig
from plants import _BrSwap, _br_answer, _br_rads, _br_slab, _br_start, _br_two
from heatpump_optimizer import optimizer as _bl_om
from heatpump_optimizer import published_plan as _bl_pub
from plants import _br_min, _br_say
from heatpump_optimizer import comfort_floor as _bl_cf, dhw_charges as _bl_dc, fabric_learning as _bl_fl
from heatpump_optimizer import heat_price as _bl_hp, learner_progress as _bl_lp, notifier as _bl_no
from heatpump_optimizer import plan_rows as _bl_pr, pump_schedule as _bl_ps, room_history as _bl_rh, sensor as _bl_se
from heatpump_optimizer import store as _bl_st, sysid as _bl_sy, zone_groups as _bl_zg
from plants import _DS_T0, _DS_OPTS, _DS_LEG, _ML_OFF, _ds_plan, _ds_pkg  # noqa: E402
from plants import _SA_T0, _sh_inputs, _sh_none  # noqa: E402
def _un_kwh(opt, space, dhw):
    """The heating kWh of a plan that no leg serves, under the solve's own floor and rule."""
    lost = _ds_legs.unserved_heating(space, dhw, _dsp_om._duty_floor(opt), _dsp_om._leg_rule(opt))
    return round(float(np.asarray(space)[lost].sum()) * 0.25, 4)
_un_stage = []
class _UnOpt(_DspOpt):
    """The production optimizer, noting what each space solve returns unserved, before the published pair."""

    def _solve_space(self, dhw_plan, *args, **kwargs):
        out = super()._solve_space(dhw_plan, *args, **kwargs)
        if (args[7] if len(args) > 7 else kwargs.get("arm", _dsp_om._BOTH)) != _dsp_om._OFF:
            _un_stage.append(_un_kwh(self, out[0], dhw_plan))
        return out
from heatpump_optimizer import config_flow as _ml_cf, const as _ml_const  # noqa: E402
from heatpump_optimizer import optimizer as _ml_om  # noqa: E402
from datetime import datetime, timedelta, timezone
from harness import FakeHass, FakeState, Results, UTC, SHIPPED_CATALOGUES, TRANSLATED_LANGS, minutes_ago, with_config
from heatpump_optimizer import presets, price_tiles, pv
from heatpump_optimizer.inputs import (
    InputReader,
    InputReading,
    normalize_power_kw,
    parse_bool,
    stale_summary,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
import ast as _ifr_ast  # noqa: E402
import asyncio as _ifr_asyncio  # noqa: E402
from heatpump_optimizer import coordinator as _ifr_cm  # noqa: E402
from heatpump_optimizer import inputs as _ifr_in  # noqa: E402
from harness import FakeEntry as _ifr_entry  # noqa: E402
import asyncio as _rb_asyncio  # noqa: E402
from datetime import timedelta as _rb_td  # noqa: E402
from types import SimpleNamespace as _rb_ns  # noqa: E402
from harness import FakeEntry as _rb_entry, FakeHass as _rb_hass  # noqa: E402
from heatpump_optimizer import pump_arbiter as _rb_pa  # noqa: E402
from heatpump_optimizer.const import CONF_ECL110_DISPLACE_SET_TOPIC as _rb_set_key  # noqa: E402
from plants import _rb_coord  # noqa: E402
import golden as _hdr_golden  # noqa: E402
import heatpump_optimizer.dhw_planner as _hdr_dp  # noqa: E402
import heatpump_optimizer.dhw_charges as _hdr_dc  # noqa: E402
import heatpump_optimizer.optimizer as _hdr_om  # noqa: E402
from heatpump_optimizer import runs as _hdr_runs  # noqa: E402
from heatpump_optimizer.thermal_model import MIN_RUNNING_DRAW_KW as _HDR_RUNS_AT  # noqa: E402
from dataclasses import replace as _hdr_with  # noqa: E402
import dataclasses  # noqa: E402
from datetime import datetime, timedelta  # noqa: E402
from types import SimpleNamespace  # noqa: E402
import numpy as np  # noqa: E402
from profiles import solve_inputs  # noqa: E402
from heatpump_optimizer.dhw_planner import DhwPlanner  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer as _StoreOpt, OptimizationConfig as _StoreCfg  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402
from plants import _dhw_ctx, _hsr_opt  # noqa: E402
from plants import _CT_PRICES, _ct_params  # noqa: E402
from datetime import timezone  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from plants import _t2_coord, plan_views_of, solved_slice  # noqa: E402
from types import SimpleNamespace as _sa_NS  # noqa: E402
import dataclasses as _sa_dc  # noqa: E402
from heatpump_optimizer import approach as _sa_ap, draw_range as _sa_dr, runs as _sa_runs  # noqa: E402
from heatpump_optimizer import optimizer as _sa_om  # noqa: E402
from heatpump_optimizer.accuracy import COP_REFUSED_OFF_ASK as _SA_OFF_ASK, MeasuredCop as _SaCop  # noqa: E402
from unittest import mock as _sa_mk  # noqa: E402
from heatpump_optimizer import duty_legs as _sa_dl  # noqa: E402
import contextlib as _sa_cl  # noqa: E402
from unittest import mock as _sa_mock  # noqa: E402
from heatpump_optimizer import sensor as _sa_sensor  # noqa: E402
from heatpump_optimizer import duty_legs as _sa_legs  # noqa: E402
from heatpump_optimizer import whatif as _sa_whatif  # noqa: E402
from heatpump_optimizer.plan_step import plan_step_start as _sa_pss  # noqa: E402
from plants import _t2_quarterly  # noqa: E402
from datetime import date as _ret_date, timedelta as _ret_timedelta  # noqa: E402
from heatpump_optimizer import price_model as _ret_pm  # noqa: E402
import dataclasses as _wc_dc  # noqa: E402
from profiles import DT as _WC_DT, house as _wc_house, prices as _wc_prices  # noqa: E402
from profiles import solve_inputs as _wc_inputs, weather as _wc_weather  # noqa: E402
from heatpump_optimizer.tariff import (  # noqa: E402
    DESCENT_HINGE_KW as _hz_w,
    PeakBilling as _HzBill,
    peak_cost as _hz_exact,
    peak_cost_batch as _hz_batch,
    peak_cost_smooth as _hz_smooth,
    threshold_excess as _hz_excess,
)
from heatpump_optimizer.thermal_model import ThermalState as _HzState  # noqa: E402
from profiles import house as _hz_house, prices as _hz_prices, weather as _hz_weather  # noqa: E402
import heatpump_optimizer.optimizer as _sco_om  # noqa: E402
import worker_deadlines as _uf_wd  # noqa: E402
from heatpump_optimizer.optimizer import ForecastSeries as _UfSeries  # noqa: E402
import golden as _cc_golden  # noqa: E402
from profiles import solve_inputs as _cc_inputs  # noqa: E402
from heatpump_optimizer import const as _cc_c  # noqa: E402
from heatpump_optimizer import runs as _cc_runs  # noqa: E402
from heatpump_optimizer import silent_mode as _cc_silent  # noqa: E402
from heatpump_optimizer import dhw_charges as _cf_dch  # noqa: E402
from heatpump_optimizer.plan_step import plan_step_start as _cf_pss  # noqa: E402
from heatpump_optimizer import battery as _mb_bat  # noqa: E402
from heatpump_optimizer import optimizer as _mb_om  # noqa: E402
import string as _cl_string  # noqa: E402
import re as _cl_re  # noqa: E402
from pathlib import Path as _ClPath  # noqa: E402
import heatpump_optimizer as _cl_integ  # noqa: E402
from harness import ha_setup_entry as _cl_setup_entry  # noqa: E402
import aiohttp as _cl_aiohttp  # noqa: E402
import logging as _cl_logging  # noqa: E402
from datetime import timezone as _cl_tz  # noqa: E402
from heatpump_optimizer import comfort_band as _cl_band, const as _cl_const  # noqa: E402
from heatpump_optimizer import price_model as _cl_pm, pump_arbiter as _cl_pump  # noqa: E402
from heatpump_optimizer import solve_gate as _cl_gate, store as _cl_store  # noqa: E402
from heatpump_optimizer import coordinator as _cl_cmod  # noqa: E402
from dataclasses import dataclass as _rc_dataclass, replace as _rc_dc_replace  # noqa: E402
import math as _hs_math  # noqa: E402
from dataclasses import replace as _hs_replace  # noqa: E402
import subprocess as _hs_sp  # noqa: E402
import bisect as _ap_bisect  # noqa: E402
from pathlib import Path as _ApPath  # noqa: E402
from heatpump_optimizer import dhw_approach as _ap  # noqa: E402
from heatpump_optimizer.const import COMBI_TANK_PRESETS as _AP_PRESETS  # noqa: E402
from heatpump_optimizer.inputs import InputReader as _ApReader  # noqa: E402
from plants import (  # noqa: E402
    _HP_MAP, _HP_STEPS, _HP_T0, _HpDhwPlanner, _HpTM, _HpTP, _hp, _hp_coord, _hp_learned_derate, _hp_mode,
    _hp_replace, _hp_sim_cops, _hp_solve, _hp_weather,
)
import dataclasses as _hpx_dc  # noqa: E402
import itertools as _hpx_it  # noqa: E402
from pathlib import Path as _HpxPath  # noqa: E402
from heatpump_optimizer import const as _hpx_const, mixing_valve as _hpx_mv  # noqa: E402
from zoneinfo import ZoneInfo as _SmbZone  # noqa: E402
from heatpump_optimizer import silent_mode as _smb_sm  # noqa: E402
from heatpump_optimizer.dhw_schedule import parse_windows as _smb_parse  # noqa: E402
from datetime import timezone as _bp_tz  # noqa: E402
from heatpump_optimizer import dhw_planner as _bp_dp  # noqa: E402
import logging as _bp_logging  # noqa: E402
from plants import _dhw_ctx as _bp_ctx  # noqa: E402
from plants import (  # noqa: E402
    _wf_mod,
    _wf_tm,
    _wf_mk,
    _WF_START,
    _WF_SC,
    _WfPlanner,
    _WF_ADOPT_ATOL,
    _WF_WOOD_CAP_K,
    _WF_DRAW_CAP_KW,
    _wf_window,
    _wf_one,
    _wf_pair,
    _wf_verdict,
    _wf_real_sim,
    _wf_real_red,
    _wf_real_pd,
    _wf_real_build,
    _wf_real_joint,
    _wf_real_lowest,
    _wf_applied,
    _wf_pd,
    _wf_builds,
    _wf_joints,
    _wf_walks,
    _wf_shipped,
    _wf_sim_spy,
    _wf_red_spy,
    _wf_pd_spy,
    _wf_build_spy,
    _wf_joint_spy,
    _wf_lowest_spy,
)
from heatpump_optimizer.runs import Approach as _CrApproach  # noqa: E402
import dataclasses  # noqa: E402
from heatpump_optimizer import coordinator as _p3c_p_cm, const as _p3c_p_c, hybrid_source as _p3c_p_hy, optimizer as _p3c_p_opt  # noqa: E402
from harness import FakeEntry as _P3cEntry, FakeHass as _P3cHass  # noqa: E402
from heatpump_optimizer import const as _pvp_const  # noqa: E402
from heatpump_optimizer import open_meteo as _pvp_om  # noqa: E402
from heatpump_optimizer import pv as _pvp_pv  # noqa: E402
from heatpump_optimizer import pv_forecast as _pvp_fc  # noqa: E402
from heatpump_optimizer.dhw_planner import DhwPlanner as _PvpDhwPlanner  # noqa: E402
from heatpump_optimizer.inputs import entry_reader as _pvp_reader  # noqa: E402
from heatpump_optimizer import const as _rmt_const  # noqa: E402
from heatpump_optimizer import grid_fee as _rmt_gf  # noqa: E402
from heatpump_optimizer import price_model as _rmt_pm  # noqa: E402
from heatpump_optimizer import tariff as _rmt_tf  # noqa: E402
from heatpump_optimizer import coordinator as _rmt_cm  # noqa: E402
from zoneinfo import ZoneInfo as _RmtZI  # noqa: E402
import asyncio as _rmt_asyncio  # noqa: E402
from types import SimpleNamespace as _RmtNS  # noqa: E402
import logging as _rmt_logging  # noqa: E402
from dataclasses import replace as _rsp_replace  # noqa: E402
from datetime import timezone as _rsp_tz  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    mixing_valve as _rsp_mv,
    payload as _rsp_pay,
    quiet_windows as _rsp_qw,
    runs as _rsp_runs,
)
from heatpump_optimizer.optimizer import (  # noqa: E402
    SolveLimits as _RspLimits,
    classify_space_steps as _rsp_classify,
    IdleContext as _rsp_context,
)
from heatpump_optimizer.slot_drivers import WeatherOutlook as _rsp_outlook  # noqa: E402
from homeassistant.util import dt as _r12sg_dt  # noqa: E402
from heatpump_optimizer import solve_gate as _r12sg_gate  # noqa: E402
from plants import _R9F13_NOW as _R12SG_NOW, _r9f13_make as _r12sg_make  # noqa: E402
import asyncio as _r12sc_aio  # noqa: E402
import copy as _r12sc_copy  # noqa: E402
import threading as _r12sc_thr  # noqa: E402
from concurrent.futures import ThreadPoolExecutor as _r12sc_Pool  # noqa: E402
from datetime import datetime as _r12sc_dt, timedelta as _r12sc_td  # noqa: E402
from unittest import mock as _r12sc_mock  # noqa: E402
from harness import FakeEntry as _r12sc_Entry  # noqa: E402
from plants import _LC_DATA as _r12sc_LC  # noqa: E402
from heatpump_optimizer import coordinator as _r12sc_cm  # noqa: E402
from heatpump_optimizer import mixing_valve as _r12sc_mv  # noqa: E402
from heatpump_optimizer import solve_gate as _r12sc_sg  # noqa: E402
from heatpump_optimizer.optimizer import optimize_in_process as _r12sc_oip  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalState as _r12sc_TS  # noqa: E402
import dataclasses as _r12sc_dc  # noqa: E402
from heatpump_optimizer import draw_range as _r12sc_dr  # noqa: E402
from heatpump_optimizer import rooms as _r12sc_rooms  # noqa: E402
from heatpump_optimizer.valve_store import SecondSource as _r12sc_Src  # noqa: E402
from heatpump_optimizer.zone_groups import ZoneGroupSpec as _r12sc_Group  # noqa: E402
from heatpump_optimizer.optimizer import ZoneComfort as _r12sc_Zone  # noqa: E402
import asyncio as _mt_aio  # noqa: E402
from dataclasses import replace as _mt_replace  # noqa: E402
from datetime import datetime as _mt_dt, timedelta as _mt_td, timezone as _mt_tz  # noqa: E402
from types import SimpleNamespace as _MtNs  # noqa: E402
from heatpump_optimizer import coordinator as _mt_coord, price_tiles as _mt_tiles, whatif as _mt_whatif  # noqa: E402
from heatpump_optimizer.away import AwayState as _MtAway, solve_bands as _mt_solve_bands  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationConfig as _MtCfg  # noqa: E402
from unittest import mock as _wm_mock  # noqa: E402
from harness import FakeEntry as _WmEntry, FakeHass as _WmHass, FakeState as _WmState  # noqa: E402
from plants import _LC_DATA as _WM_DATA  # noqa: E402
from heatpump_optimizer import solve_gate as _wm_gate  # noqa: E402
from heatpump_optimizer import pv as _ms_pv  # noqa: E402
import numpy as _ms_np  # noqa: E402
from homeassistant.util import dt as _fh_dt  # noqa: E402
from plants import _ms_at, _ms_close, _ms_coord, _ms_hourly, _ms_mean, _ms_pending, _ms_t  # noqa: E402
from heatpump_optimizer import ledger as _ms_l  # noqa: E402
from datetime import datetime as _ms_dt  # noqa: E402
from datetime import timezone as _ms_tz  # noqa: E402
from generality_matrix import TWO_ZONE_KEYS as _MX_TWO, generate_covering_array as _mx_pairs
from harness import FakeState as _MxState
from heatpump_optimizer import price_model as _mx_prices
from plants import _m47_try  # noqa: E402
import pickle as _ro_pickle  # noqa: E402
from heatpump_optimizer import dhw_charges as _ro_charges  # noqa: E402
import asyncio  # noqa: E402
from datetime import datetime, timezone  # noqa: E402
from zoneinfo import ZoneInfo as _AwZone  # noqa: E402
from homeassistant.util import dt as _wp_dt  # noqa: E402
from heatpump_optimizer import away as _ec_away  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationConfig  # noqa: E402
from dataclasses import replace  # noqa: E402
from datetime import datetime as _pf_dt  # noqa: E402
import logging as _pf_log  # noqa: E402
import plant_cells as _pf_pc  # noqa: E402
from plant_cells import cell_plant as _pf_plant, cell_state as _pf_state  # noqa: E402
from profiles import solve_inputs as _pf_inputs  # noqa: E402
from heatpump_optimizer import battery as _pf_battery, thermal_model as _pf_tm  # noqa: E402
from heatpump_optimizer.dhw_planner import DhwPlanner as _PfPlanner  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer as _PfOpt, OptimizationConfig as _PfCfg  # noqa: E402
import os as _pub_os  # noqa: E402
import subprocess as _pub_sub  # noqa: E402
from dataclasses import replace as _pub_with  # noqa: E402
from datetime import datetime as _pub_dt, timedelta as _pub_td, timezone as _pub_tz  # noqa: E402
from heatpump_optimizer import published_plan as _pub  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationResult as _PubResult  # noqa: E402
from heatpump_optimizer import plan_rows as _pub_draw  # noqa: E402
from heatpump_optimizer.payload import PlanHorizon as _PubHorizon  # noqa: E402
from heatpump_optimizer.diagnostics import _plan_summary as _pub_summary  # noqa: E402
from heatpump_optimizer import dhw_charges as _cbs_dc  # noqa: E402
from functools import partial as _wl_partial  # noqa: E402
from heatpump_optimizer.lockstep import run_together as _wl_together  # noqa: E402
import itertools as _nz_it  # noqa: E402
from dataclasses import replace as _nz_replace  # noqa: E402
from heatpump_optimizer import away as _nz_away, price_tiles as _nz_tiles, whatif as _nz_whatif  # noqa: E402
from heatpump_optimizer.zone_groups import ZoneGroupSpec as _NzSpec, serialize_zone_groups as _nz_stored  # noqa: E402
from heatpump_optimizer import rooms as _nz_rooms, zone_solver as _nz_zs  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalState as _NzState, WeatherSeries as _NzWeather  # noqa: E402
from profiles import house as _nz_plant, solve_inputs as _nz_inputs  # noqa: E402
from heatpump_optimizer.zone_groups import legacy_zone_groups as _nz_floors_of  # noqa: E402
from heatpump_optimizer import valve_store as _nz_vs  # noqa: E402
from heatpump_optimizer import slot_drivers as _nz_sd  # noqa: E402
from heatpump_optimizer import room_source as _nz_rs  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig as _NzEntry, choice_repairs as _nz_repairs  # noqa: E402
from heatpump_optimizer.zone_groups import legacy_zone_groups as _nz_legacy  # noqa: E402
R.section("Part 0 of the slow-device group: a tank full before its hour gives up what the hour puts back")
from heatpump_optimizer.dhw_charges import hold_to_the_hour as _hh_ship  # noqa: E402
def _hh_solve(start_c, clamped, start_cost=0.0, pins=None, hysteresis=None, budget=18750.0):
    """The design's row: a 200 L tank asked for 55 °C at 05:45, power dear from 05:00; solved under ``budget``."""
    params = _DspTP.from_config({"topology_layout": "no_valve", "dhw_enabled": True, "dhw_tank_volume": 200.0,
                                 "dhw_temp_entity": "sensor.tank", "dhw_windows": "06:00-08:30, 17:00-22:00"})
    opt = _UnOpt(_DspTM(params), _DspCfg(horizon_hours=24, time_step_minutes=15, target_temp=21.0, min_temp=20.0,
                                         max_temp=23.5, clamp_planned_levels=clamped, cycling_cost=start_cost))
    t = np.arange(96) / 4
    dear = np.where((t < 5) | ((t > 12) & (t < 15)), 0.5, 1.5) + 0.1 * np.sin(t)
    asked = solve_inputs(
        initial_state=_UnState(room_temperature=21.0, dhw_temperature=start_c, dhw_start_hysteresis_k=hysteresis), prices=dear, dhw_pins=pins,
        outdoor_temps=-2 + 4 * np.sin(2 * np.pi * (t - 9) / 24), start_time=datetime(2026, 1, 15))
    res = opt.optimize(inputs=replace(asked, limits=replace(asked.limits, work_budget=budget)))
    return res, np.asarray(res.dhw_power_schedule), np.asarray(res.dhw_temp_trajectory) - np.r_[0.0, opt._dhw_requirement]
for _hh_start, _hh_clamped, _hh_cost, _hh_low in ((50.0, False, 0.0, 0.6), (46.0, True, 0.0, 1.0), (46.0, False, 0.5, 1.0)):
    _hh_res, _hh_plan, _hh_over = _hh_solve(_hh_start, _hh_clamped, _hh_cost)
    R.check(
        f"a 200 L tank from {_hh_start:.0f} C, levels {'held to the floor' if _hh_clamped else 'cycled'}, a start at {_hh_cost}: the hour it is asked "
        "to be full at is met, by a whole lowest level there",
        _hh_res.dhw_breach_cost == 0.0 and _hh_over[24] >= -0.05 and _hh_plan[23] >= _hh_low - 1e-9
        and max(_hh_res.dhw_temp_trajectory) <= 55.01,
        f"miss {_hh_res.dhw_breach_cost:.1f}, over {_hh_over[24]:.3f} K, plan {_hh_plan[17:27]}",
    )
_hh_moves = []
for _hh_budget in (None, 18750.0):
    _hh_asked_for = []
    with _sa_mk.patch("heatpump_optimizer.dhw_charges.hold_to_the_hour", lambda plan, *_a, _seen=_hh_asked_for: _seen.append(1) or plan):
        _hh_unheld = _hh_solve(50.0, False, budget=_hh_budget)[1]
    _hh_moves.append((bool(_hh_asked_for), bool(np.array_equal(_hh_unheld, _hh_solve(50.0, False, budget=_hh_budget)[1]))))
R.check("a full solve is never held to the hour and ships the plan it chose; the same solve under a budget is",
        _hh_moves == [(False, True), (True, False)], f"{_hh_moves}")
_hh_pinned = _hh_solve(50.0, False, pins=np.where(np.arange(96) == 23, 0.0, np.nan))[1]
_hh_warm_start = _hh_solve(50.0, False, hysteresis=5.0)[1]
_hh_elsewhere = _hh_solve(50.0, False, pins=np.where(np.arange(96) == 40, 0.0, np.nan))[1]
R.check("the hour stays empty where a pin forces it off, not where one forces another step off, and where the pump would not start on so warm a tank",
        _hh_pinned[23] == 0.0 and _hh_warm_start[23] == 0.0 and _hh_elsewhere[23] > 0.0, f"{_hh_pinned[17:27]} {_hh_warm_start[17:27]}")
def _hh_hold(*asked, highest=4.0):
    return _hh_ship(*asked, highest)
_HH_NEED, _HH_TOP = np.r_[np.full(5, 40.0), 55.0, np.full(2, 40.0)], np.full(8, 55.0)
_HH_PLAN = np.array([0.0, 0.0, 2.5, 0.0, 0.0, 0.0, 0.0, 0.0])  # 45 C, 4 K a kWh, 0.2 K lost a step: 55.0 at its end, 54.2 at the hour
def _hh_walk(plan):
    return np.r_[45.0, 45.0 + np.cumsum(4.0 * plan - np.r_[0.0, 0.0, 0.0, np.full(5, 0.2)])]
def _hh_run(plan=_HH_PLAN, need=_HH_NEED, lowest=0.6, may=lambda *_a: True, least=0.15):
    return _hh_hold(plan, _hh_walk, need, _HH_TOP, lowest, least, may, lambda plan: plan)
_hh_got = _hh_run()
_hh_asked = []
R.check(
    "the charge before gives up exactly what the lowest level puts back, and the tank stands at its ceiling at the hour",
    np.isclose(_hh_got[5], 0.6) and np.isclose(_hh_got[2], 2.05, atol=1e-3) and 54.99 < _hh_walk(_hh_got)[6] <= 55.0
    and np.count_nonzero(_hh_got) == 2,
    f"{_hh_got} {_hh_walk(_hh_got)}",
)
R.check(
    "nothing moves where nothing is missed, and where the missed step may not be charged, asked on the new plan's own walk",
    _hh_run(need=np.full(8, 40.0)) is _HH_PLAN
    and _hh_run(may=lambda plan, temps, hour: _hh_asked.append((plan[hour], temps[hour + 1], hour))) is _HH_PLAN
    and len(_hh_asked) == 1 and np.allclose(_hh_asked[0], (0.6, 55.0, 5), atol=1e-2),
    f"{_hh_asked}",
)
def _hh_clamp(plan):
    """The planner's own: no step ends over 55 C."""
    plan, temp = np.array(plan, dtype=float), 45.0
    for i in range(8):
        lost = 0.2 if i >= 3 else 0.0
        plan[i] = min(plan[i], max(0.0, (55.0 + lost - temp) / 4.0))
        temp += 4.0 * plan[i] - lost
    return plan
_hh_later = [_hh_hold(np.r_[0.0, 0.0, 2.5, 0.0, 0.0, 0.0, 0.0, 0.4], _hh_walk, _HH_NEED, _HH_TOP, 0.6, least, lambda *_a: True, _hh_clamp)
             for least in (0.05, 0.15)]
R.check("a later charge keeps what the warmer tank has room for, goes where that is under the least level, and no step ends over its ceiling",
        all(np.isclose(p[5], 0.6) and _hh_walk(p).max() <= 55.001 for p in _hh_later) and np.isclose(_hh_later[0][7], 0.1, atol=1e-3)
        and _hh_later[1][7] == 0.0, f"{_hh_later}")
_hh_walks = []
def _hh_counted(plan):
    _hh_walks.append(np.array(plan))
    return _hh_walk(plan)
_hh_busy = np.r_[0.0, 0.0, 2.2, 0.0, 0.0, 0.2, 0.0, 0.0]
R.check("an hour that already charges is left as it is, with no plan tried", _hh_hold(
    _hh_busy, _hh_counted, _HH_NEED, _HH_TOP, 0.6, 0.15, lambda *_a: True, lambda plan: plan) is _hh_busy and len(_hh_walks) == 1, f"{len(_hh_walks)}")
_hh_moved, _hh_weak = (_hh_hold(np.r_[0.0, 0.0, 15.0 / 16.0, np.zeros(5)], lambda p: np.r_[40.0, 40.0 + np.cumsum(16.0 * p - np.r_[0.0, 0.0, 0.0, np.full(5, 0.4)])],
                     np.where(_HH_NEED < 50.0, 25.0, _HH_NEED), _HH_TOP, 0.6, 0.15, lambda *_a: True, lambda plan: plan, highest=most) for most in (4.0, 1.0))
R.check("in a tank one lowest step nearly fills, the hour takes the whole charge and what the tank lost by then, up to the pump's highest level, and none is left before",
        np.count_nonzero(_hh_moved) == 1 and np.isclose(_hh_moved[5], (15.0 + 1.2) / 16.0, atol=1e-3) and np.allclose(_hh_weak[[2, 5]], (0.0, 1.0)), f"{_hh_moved} {_hh_weak}")
_hh_low = _hh_hold(np.r_[0.0, 0.0, 0.3, np.zeros(5)], lambda p: _hh_walk(p) + 6.0, _HH_NEED, _HH_TOP, 0.6, 0.15, lambda *_a: True, lambda plan: plan)
R.check("a small charge before the hour is never made larger: the hour gets its lowest step beside it",
        np.isclose(_hh_low[2], 0.3) and np.isclose(_hh_low[5], 0.6), f"{_hh_low}")
_hh_steady = np.r_[np.full(2, 40.0), np.full(3, 54.0), 55.0, np.full(2, 40.0)]
R.check("nothing moves where the smaller charge would leave another step shorter than before",
        _hh_run(need=_hh_steady) is _HH_PLAN, f"{_hh_run(need=_hh_steady)}")
def _hh_warm(plan):
    """The same tank 8.0 K warmer: 52.4 C at the hour, where a lowest step of 2.4 K would not fit, or 52.7 with 0.3 K less of it."""
    return _hh_walk(plan) + 8.0
def _hh_fill(plan, least=0.15, warmer=0.0):
    return _hh_hold(plan, lambda p: _hh_warm(p) + warmer, _HH_NEED, _HH_TOP, 0.6, least, lambda *_a: True, lambda plan: plan)
_hh_alone, _hh_gone, _hh_tiny = _hh_fill(np.zeros(8), warmer=0.5), _hh_fill(np.r_[0.0, 0.0, 0.3, np.zeros(5)], warmer=0.5), np.zeros(8)
R.check(
    "a tank with too little room for a whole lowest step gets the part that fills it, a small charge before it gone; not where runs hold "
    "the pump's floor, and not under the least level hot water is planned at",
    np.isclose(_hh_alone[5], 0.525, atol=1e-3) and np.count_nonzero(_hh_alone) == 1 and np.isclose(_hh_gone[5], 0.525, atol=1e-3)
    and _hh_gone[2] == 0.0 and _hh_fill(_hh_tiny, 1.0, 0.5) is _hh_tiny and _hh_fill(_hh_tiny, warmer=2.1) is _hh_tiny
    and _hh_fill(_hh_tiny, warmer=1.9)[5] > 0.15,
    f"{_hh_alone} {_hh_gone} {_hh_fill(_hh_tiny, warmer=2.1)} {_hh_fill(_hh_tiny, warmer=1.9)}",
)
def _sp_room(clamped: bool, hot_kw: float) -> float:
    """The kW space heating may take beside ``hot_kw`` of planned hot water, in a step capped at 1.5 kW in all."""
    opt = _UnOpt(_DspTM(_DspTP(min_electrical_power=1.0, max_electrical_power=5.0)), _DspCfg(clamp_planned_levels=clamped))
    h = SimpleNamespace(power_caps=None, power_caps_extra=np.full(96, 1.5), space_pins=None)
    return float(_dsp_om._space_scope(opt, h, None, np.full(96, hot_kw), 5.0, lambda *a: 0.0, lambda *a: np.zeros(1))[0][0])
_sp_rooms = [round(_sp_room(*_a), 6) for _a in ((True, 0.7), (False, 0.7), (True, 1.2))]
R.check("a power cap is lowered by the hot water that ships: planned under the pump's floor it ships at the floor, where levels are held to it",
        _sp_rooms == [0.5, 0.8, 0.3], str(_sp_rooms))
R.section("A solve's budget: what it drops, what it never drops, and the houses no shortened plan enters")
import plant_cells as _wk_cells  # noqa: E402
from heatpump_optimizer import work as _wk  # noqa: E402
from heatpump_optimizer import solve_gate as _wk_sg  # noqa: E402
from heatpump_optimizer.zone_groups import ZoneGroupSpec as _WkGroup  # noqa: E402
_WK_HOUSE = {"topology_layout": "no_valve", "dhw_enabled": True, "dhw_tank_volume": 200.0, "dhw_temp_entity": "sensor.tank",
             "dhw_windows": "06:00-08:30, 17:00-22:00"}
_WK_T = np.arange(96) / 4
_WK_PRICES = np.where((_WK_T < 5) | ((_WK_T > 12) & (_WK_T < 15)), 0.5, 1.5) + 0.1 * np.sin(_WK_T)
def _wk_case(house={}, config={}, state={}, limits={}, **series):
    """An admitted house with its own tank on a cold day, and what a row changes in it: parameters, config, inputs."""
    params = _DspTP.from_config({**_WK_HOUSE, **house})
    cfg = _DspCfg(**{"horizon_hours": 24, "time_step_minutes": 15, "target_temp": 21.0, "min_temp": 20.0, "max_temp": 23.5, **config})
    inputs = solve_inputs(**{
        "initial_state": _UnState(**{"room_temperature": 21.0, "dhw_temperature": 50.0, **state}), "prices": _WK_PRICES,
        "outdoor_temps": -2 + 4 * np.sin(2 * np.pi * (_WK_T - 9) / 24), "start_time": datetime(2026, 1, 15), **limits, **series})
    return params, cfg, inputs
def _wk_solve(case, budget):
    params, cfg, inputs = case
    return _UnOpt(_DspTM(params), cfg).optimize(inputs=replace(inputs, limits=replace(inputs.limits, work_budget=budget)))
def _wk_bytes(res):
    return b"".join(np.asarray(x, dtype=float).tobytes() for x in (res.power_schedule, res.dhw_power_schedule, res.room_temp_trajectory))
_wk_full, _wk_least, _wk_again = (_wk_solve(_wk_case(), b) for b in (None, _wk.LEAST_UNITS, _wk.LEAST_UNITS))
R.check(
    "the minimum budget gives a whole finite plan that serves the hot water, spends far less, says what it dropped, and gives the same bytes twice",
    all(np.isfinite(_wk_least.power_schedule)) and len(_wk_least.power_schedule) == len(_wk_least.dhw_power_schedule) == 96
    and _wk_least.dhw_breach_cost == 0.0 and _wk_least.work_spent < 0.6 * _wk_full.work_spent and _wk_least.work_dropped.get("starts", 0) > 0
    and _wk_bytes(_wk_least) == _wk_bytes(_wk_again) and _wk_least.work_spent == _wk_again.work_spent,
    f"spent {_wk_full.work_spent} and {_wk_least.work_spent}, dropped {_wk_least.work_dropped}",
)
R.check("a full solve carries no budget and drops nothing", (_wk_full.work_budget, _wk_full.work_dropped) == (None, {}), f"{_wk_full.work_dropped}")
with _sa_mk.patch("heatpump_optimizer.dhw_charges.hold_to_the_hour", lambda plan, *_a: plan):
    _wk_ample = _wk_solve(_wk_case(), 1e9)
R.check("a budget nothing reaches changes no byte of the plan but the hour it is held to", _wk_bytes(_wk_ample) == _wk_bytes(_wk_full) and _wk_ample.work_dropped == {},
        f"{_wk_ample.work_dropped}")
_wk_starved = _wk_solve(_wk_case(), 1.0)
R.check(
    "a descent that ends on its cap is reported, and even one unit leaves a whole plan with its hot water",
    _wk_starved.work_dropped.get("evaluations", 0) > 0 and len(_wk_starved.power_schedule) == 96 and _wk_starved.dhw_breach_cost == 0.0,
    f"{_wk_starved.work_dropped}",
)
_wk_m = _wk.Work(9600.0)
_wk_plain = _wk.Work()
R.check(
    "the meter: half of what is left is shared by the descents, each start keeps 40 evaluations or gives way to fewer, and one always runs",
    _wk_m.descents(8, 96) == (1, 50) and _wk.Work(9600.0 * 2).descents(8, 96) == (2, 50) and _wk.Work(9600.0 * 2).descents(1, 96) == (1, 100)
    and _wk.Work(7680.0).descents(1, 96) == (1, 40) and _wk.Work(2 * 7680.0).descents(2, 96) == (2, 40) and _wk.Work(2 * 7680.0 - 192).descents(2, 96) == (1, 79)
    and _wk.Work(10.0).descents(3, 96) == (1, 2) and _wk_m.dropped == {"starts": 7} and _wk_m.cap(96) == 25
    and _wk_plain.descents(8, 96) == (8, None) and _wk_plain.cap(96) is None,
    f"{_wk_m.dropped} {_wk_m.cap(96)}",
)
_wk_m = _wk.Work(1000.0)
_wk_m.as_arm(lambda: _wk_m.charge(400.0))
_wk_ran = []
for _wk_arm in _wk_m.affordable("arms", ("a", "b", "c")):
    _wk_ran.append(_wk_arm)
    _wk_m.charge(300.0 if _wk_arm == "a" else 0.0)
_wk_edge = _wk.Work(100.0)
R.check(
    "an optional stage starts only where what is left covers its like, the edge included; the first repair round asks a fifth of the budget",
    _wk_ran == ["a"] and _wk_m.dropped == {"arms": 1} and _wk_edge.affords("x", 100.0) and not _wk_edge.affords("x", 100.1)
    and _wk.Work(100.0).affords_repair(True) and _wk_plain.affords_repair(False)
    and [(m.charge(81.0), m.affords_repair(True))[1] for m in (_wk.Work(100.0),)] == [False]
    and [(m.as_arm(lambda: m.charge(60.0)), m.affords_repair(False), m.affords_repair(True))[1:] for m in (_wk.Work(100.0),)] == [(False, True)],
    f"{_wk_ran} {_wk_m.dropped}",
)
from heatpump_optimizer import dhw_planner as _wk_dp  # noqa: E402
_wk_programs, _wk_linprog, _wk_charge, _wk_charges = [], _wk_dp.linprog, _wk.Work.charge, []
_wk_dp.linprog = lambda *a, **k: _wk_programs.append(_wk_charges[-1]) or _wk_linprog(*a, **k)
_wk.Work.charge = lambda self, units: _wk_charges.append(units) or _wk_charge(self, units)
try:
    _wk_plan_walks = _wk_dp.DhwPlanner(_DspTM(_wk_case()[0]), _wk_case()[1], None, None)
    _wk_cold, _wk_zero, _wk_temps = np.full(96, -2.0), np.zeros(96), np.full(97, 50.0)
    _wk_one = []
    for _wk_walk in (lambda: _wk_plan_walks._dhw_plan_temps(_wk_zero, 50.0, _wk_cold, _wk_zero, 0.25),
                     lambda: _wk_plan_walks._dhw_extend_temps(_wk_temps, 40, _wk_zero, _wk_cold, _wk_zero, 0.25, None, None),
                     lambda: _wk_plan_walks._clamp_dhw_to_capacity(_wk_zero, 50.0, _wk_cold, _wk_zero, 0.25, np.full(96, 55.0))):
        _wk_charges.clear()
        _wk_walk()
        _wk_one.append(sum(_wk_charges))
    _wk_charges.clear()
    _wk_programs.clear()
    _wk_solve(_wk_case(config={"cycling_cost": 0.5}), _wk.LEAST_UNITS)
finally:
    _wk_dp.linprog, _wk.Work.charge = _wk_linprog, _wk_charge
R.check("the tank's walks, its linear programs and its priced charge program are charged to the solve",
        _wk_one == [24.0, 14.0, 24.0] and _wk_programs and set(_wk_programs) == {96}
        and _wk_charges.count(_wk.PROGRAM_STEP_UNITS) >= 96, f"{_wk_one} {_wk_programs}")
from heatpump_optimizer import dhw_charges as _wk_dc  # noqa: E402
def _wk_rounds(budget, spent):
    """The cap-repair rounds solved with ``spent`` of ``budget`` gone, each costing what an arm does."""
    meter, solved = _wk.begin(budget), []
    meter.as_arm(lambda: meter.charge(spent))
    done = SimpleNamespace(full_steps=None, unpriced_space=None, power_schedule=[], dhw_power_schedule=[])
    _wk_dc.repair_caps(done, 3, lambda result: True, lambda _r: (), lambda _s: solved.append(meter.charge(spent)) or done,
                       lambda left, _right: left, lambda: 1)
    _wk.begin(None)
    return len(solved), meter.dropped
_wk_repairs = [_wk_rounds(None, 40.0), _wk_rounds(100.0, 40.0), _wk_rounds(100.0, 90.0)]
R.check("a cap repair starts a round only where the budget covers it, and every round without one",
        _wk_repairs == [(3, {}), (1, {"repair": 1}), (0, {"repair": 1})], f"{_wk_repairs}")
_wk_kept_fns = (_wk_dc.commit_charges, _wk_dc.hold_to_the_hour)
try:
    _wk_dc.commit_charges = lambda _planner, plan, *_a: plan
    _wk_dc.hold_to_the_hour = lambda _p, _w, _n, _c, lowest, least, _may, _clamp, highest: (lowest, least, highest)
    _wk_ship = []
    for _wk_combi, _wk_runs, _wk_units in ((True, None, 9.0), (False, None, 9.0), (False, object(), 9.0), (False, None, None)):
        _wk.begin(_wk_units)
        _wk_pl = SimpleNamespace(charge_runs=_wk_runs, _ctx_temps=len, model=SimpleNamespace(
            params=SimpleNamespace(combi_tank_active=_wk_combi, min_electrical_power=1.0)))
        _wk_ship.append(_wk_dc.ship_charges(_wk_pl, "plan", (SimpleNamespace(p_dhw_max=4.0, min_run_power=0.6), 50.0, None),
                                            (np.zeros(2), np.zeros(2)), None, None, None))
finally:
    _wk_dc.commit_charges, _wk_dc.hold_to_the_hour = _wk_kept_fns
    _wk.begin(None)
R.check("the hour is held at the planner's lowest level, at the pump's floor where runs are planned, not on a combi store and not in a full solve",
        _wk_ship == ["plan", (0.6, 0.15, 4.0), (1.0, 1.0, 4.0), "plan"], f"{_wk_ship}")
_WK_LEVEL = 1.0
_WK_FOUR = {**_wk_cells.TWO_TANK, "wood_furnace_enabled": True}
_WK_STORE = {"topology_layout": "single_tank_valve", "buffer_tank_volume": 500.0, "buffer_tank_temp_entity": "sensor.b", "mixing_valve_mode": "manual"}
_WK_TWO = {"two_zone_mode": "on", "upper_floor_thermal_mass": 4.0, "lower_floor_thermal_mass": 6.0, "upper_floor_heat_loss": 0.08,
           "lower_floor_heat_loss": 0.07, "inter_zone_heat_transfer": 0.1, "radiator_power_fraction": 0.5}
_WK_OFF = np.isin(np.arange(96), range(88, 96))
def _wk_capped(kw, steps=slice(40, 41), rest=np.inf):
    caps = np.full(96, rest)
    caps[steps] = kw
    return {"power_caps_extra": caps}
def _wk_why(*case, minutes=30.0, **more):
    return _wk.refusal(*_wk_case(*case, **more), minutes)
_wk_flat = {spread: _wk_why(prices=1.0 + spread * np.linspace(-0.5, 0.5, 96)) for spread in (0.49, 0.51)}
_wk_reasons = {
    "store_makes_hot_water": _wk_why({**_WK_STORE, "dhw_combi_tank_enabled": True}),
    "store_makes_hot_water, coil": _wk_why({"dhw_wood_coil_enabled": True}),
    "four_way_valve": _wk_why(_WK_FOUR),
    "zones_without_store": _wk_why(_WK_TWO),
    "quiet_hours": _wk_why(limits={"off_steps": _WK_OFF}),
    "power_cap_under_lowest_level": _wk_why(limits=_wk_capped(_WK_LEVEL - 0.01)),
    "flat_prices": _wk_flat[0.49],
    "negative_prices": _wk_why(prices=_WK_PRICES - 0.45),
    "little_to_heat": _wk_why(outdoor_temps=np.full(96, 18.0)),
    "pump_too_small": _wk_why({"heat_pump_max_power": 1.0}, outdoor_temps=np.full(96, -20.0)),
    "house_cools_too_fast": _wk_why(config={"min_temp": 20.95}), "tank_empties_in_a_step": _wk_why({"dhw_tank_volume": 30.0}),
}
_wk_day_caps = [_wk_why(outdoor_temps=np.full(96, -1.0), limits=_wk_capped(kw, slice(None))) for kw in (1.45, 1.6)]
_wk_part_cap = _wk_why(outdoor_temps=np.full(96, -1.0), limits=_wk_capped(1.45, slice(0, 48)))
R.check("a pump that a power cap leaves too small for the day is refused as one that is; the same cap over half the day is admitted",
        _wk_day_caps == ["pump_too_small", ""] and _wk_part_cap == "", f"{_wk_day_caps} {_wk_part_cap}")
R.check("each house no shortened plan enters is refused by its name", all(got == name.split(",")[0] for name, got in _wk_reasons.items()), f"{_wk_reasons}")
_wk_admitted = {
    "plain": _wk_why(), "one tank with a valve": _wk_why(_WK_STORE), "two zones with a store": _wk_why({**_WK_STORE, **_WK_TWO}),
    "an Off mask with no step": _wk_why(limits={"off_steps": np.zeros(96, dtype=bool)}), "spread": _wk_flat[0.51],
    "no price under zero": _wk_why(prices=_WK_PRICES - 0.40), "a day a little colder": _wk_why(outdoor_temps=np.full(96, 14.0)),
}
R.check("and the same house without the reason is admitted", set(_wk_admitted.values()) == {""}, f"{_wk_admitted}")
def _wk_day(outdoor, dhw=None, sun=None, two=False, dt=0.25, hours=24, **over):
    params = replace(_DspTP.from_config({**_WK_STORE, **(_WK_TWO if two else {}), "dhw_enabled": dhw is not None}), **{
        "slab_thermal_mass": 2.0, "room_thermal_mass": 10.0, "heat_loss_coefficient": 0.2, "window_area": 10.0, "dhw_daily_consumption": 200.0,
        "dhw_tank_volume": 500.0, "dhw_min_temp": 45.0, "upper_floor_heat_loss": 0.15, "lower_floor_heat_loss": 0.05,
        "upper_floor_thermal_mass": 7.5, "lower_floor_thermal_mass": 2.5, "max_electrical_power": 5.0, **over})
    n = round(hours / dt)
    return _wk.refusal(params, _DspCfg(horizon_hours=hours, time_step_minutes=round(dt * 60), target_temp=21.0, min_temp=20.0, max_temp=23.5),
                       solve_inputs(initial_state=_UnState(room_temperature=21.0, dhw_temperature=50.0 if dhw is None else dhw),
                                    prices=np.resize([0.5, 1.5], n), outdoor_temps=np.full(n, outdoor), solar_radiation=None if sun is None else np.full(n, sun),
                                    start_time=datetime(2026, 1, 15)), 30.0)
_wk_edges = {
    # 17 kWh, 5 beyond what the house holds, at 15.958 C
    "house alone": (_wk_day(15.94), _wk_day(15.98)), "two floors": (_wk_day(15.94, two=True), _wk_day(15.98, two=True)),
    "a longer horizon": (_wk_day(15.94, hours=36), _wk_day(15.98, hours=36)), "half-hour steps": (_wk_day(15.94, dt=0.5), _wk_day(15.98, dt=0.5)),
    "half a day": (_wk_day(13.44, hours=12), _wk_day(13.48, hours=12)),
    # 100 W/m2 through 10 m2 bring 6 kWh: 23 kWh, at 14.708 C
    "sun": (_wk_day(14.69, sun=100.0), _wk_day(14.73, sun=100.0)),
    # 8 kWh with hot water to make, at 17.833 C; and a tank that holds all but 5 kWh of the day's 8.12, at 50.379 C
    "hot water": (_wk_day(17.81, 45.0), _wk_day(17.85, 45.0)), "warm tank": (_wk_day(17.0, 50.36), _wk_day(17.0, 50.40)),
}
R.check("a day with little to heat is known by its sums: the need, what house and tank hold, the sun, two floors, any step and the first day alone",
        all(pair == ("", "little_to_heat") for pair in _wk_edges.values()), f"{_wk_edges}")
def _wk_house(house=0.5, two=False, **over):
    return replace(_DspTP.from_config({**_WK_STORE, **(_WK_TWO if two else {}), "dhw_enabled": False}), **{
        "slab_thermal_mass": 5.0, "slab_heat_transfer": 1.0, "room_thermal_mass": 10.0, "heat_loss_coefficient": house,
        "upper_floor_heat_loss": house * 0.6, "lower_floor_heat_loss": house * 0.4, "upper_floor_thermal_mass": 7.0, "lower_floor_thermal_mass": 3.0, **over})
def _wk_sinks(hours, loss=0.5, mass=15.0):
    return 2.0 * (1.0 - np.exp(-hours * loss / mass))
_wk_slab = dict(thermal_mass_kwh_per_k=5.0, emitter_kind="slab", slab_mass_kwh_per_k=2.0, slab_transfer_kw_per_k=0.5)
_wk_reserves = {
    "one zone": (_wk.reserve_k(_wk_house(), 30.0), _wk_sinks(5.5)), "two floors": (_wk.reserve_k(_wk_house(two=True), 30.0), _wk_sinks(5.5)),
    "a cycle of two hours": (_wk.reserve_k(_wk_house(), 120.0), _wk_sinks(7.0)),
    "the learned loss": (_wk.reserve_k(_wk_house(house_heat_loss_scale=1.4), 30.0), _wk_sinks(5.5, 0.7)),
    "no slab": (_wk.reserve_k(_wk_house(slab_thermal_mass=0.0), 30.0), _wk_sinks(0.6, mass=10.1)),  # the model keeps 0.1 kWh/K
    "groups": (_wk.reserve_k(_wk_house(zone_groups=(_WkGroup("a", "a", **_wk_slab), _WkGroup("b", "b", thermal_mass_kwh_per_k=6.0)),
                                       zone_loss_ratios=(1.0, 1.0)), 30.0), _wk_sinks(4.5, mass=13.0)),
}
R.check("the reserve is how far a day 2 K colder takes the house before new heat passes the slab: by its loss as learned, all its mass, the cycle's length",
        all(np.isclose(got, want, rtol=1e-9) for got, want in _wk_reserves.values()), f"{_wk_reserves}")
_wk_asked = _wk_case()[2]
_wk_margins = [_wk.shortened(_wk_house(), replace(_wk_asked, limits=replace(_wk_asked.limits, min_temp_margins=given)), 18750.0, 30.0).limits
               for given in (None, np.linspace(0.0, 0.5, 96))]
R.check("a shortened solve carries the budget and its floors raised by the reserve, on top of the margins it was given",
        all(got.work_budget == 18750.0 for got in _wk_margins) and np.allclose(_wk_margins[0].min_temp_margins, _wk_sinks(5.5))
        and np.allclose(_wk_margins[1].min_temp_margins, _wk_sinks(5.5) + np.linspace(0.0, 0.5, 96)) and _wk_asked.limits.min_temp_margins is None,
        f"{_wk_margins[0].min_temp_margins[:2]} {_wk_margins[1].min_temp_margins[-1]}")
@_rc_dataclass(frozen=True)
class _WkRecord:
    params: object
    config: object
    inputs: object
def _wk_gated(minutes, pace, floor=20.0, **house):
    """The gate, and the record it sends for this house, on a computer with ``pace`` that solves every ``minutes``."""
    gate = _wk_sg.SolveGate(pace=pace)
    record = _WkRecord(*_wk_case(house, {"min_temp": floor}))
    return gate, record, _wk_sg.paced(gate, record, minutes)
_wk_slow, _wk_sent = _wk.Pace(kills=1, row=1), {}
for _wk_minutes in (30.0, 120.0):
    _wk_g, _wk_rec, _wk_out = _wk_gated(_wk_minutes, _wk_slow)
    _wk_sent[_wk_minutes] = (float(_wk_out.inputs.limits.min_temp_margins[0]), _wk.reserve_k(_wk_rec.params, _wk_minutes), _wk_out.inputs.limits.work_budget)
_wk_edge = [_wk_gated(minutes, _wk_slow, 21.0 - sum(want for _got, want, _units in _wk_sent.values()) / 2.0)[0].refused for minutes in _wk_sent]
_wk_healthy, _wk_small = _wk_gated(30.0, _wk.Pace()), _wk_gated(30.0, _wk_slow, dhw_tank_volume=30.0)
R.check("the gate sends a shortened solve with the reserve of its own interval; a healthy computer's record and a refused house's go as they came",
        all(got == want > 0.0 and units == _wk.FIRST_UNITS for got, want, units in _wk_sent.values()) and _wk_sent[30.0][0] < _wk_sent[120.0][0]
        and _wk_healthy[2] is _wk_healthy[1] and _wk_healthy[0].refused == "" and _wk_small[2] is _wk_small[1]
        and _wk_small[0].refused == "tank_empties_in_a_step" and _wk_edge == ["", "house_cools_too_fast"], f"{_wk_sent} {_wk_small[0].refused} {_wk_edge}")
def _wk_holds(floor=20.0, tank=None, step=15, **over):
    params = replace(_wk_house(**over), dhw_enabled=tank is not None, dhw_tank_volume=tank or 300.0, dhw_windows=[], dhw_daily_consumption=200.0,
                     dhw_setpoint=55.0, dhw_min_temp=45.0, dhw_inlet_temp=10.0, dhw_hourly_draw_pattern=[18.0 if h == 7 else 6.0 if h == 8 else 0.0 for h in range(24)])
    return _wk._held_refusal(params, _DspCfg(horizon_hours=24, time_step_minutes=step, target_temp=21.0, min_temp=floor, max_temp=23.5), 30.0)
_wk_band = _wk_holds(21.0 - _wk_sinks(5.5) - 0.001), _wk_holds(21.0 - _wk_sinks(5.5) + 0.001)
_wk_tank = [(_wk_holds(tank=litres * 1.001, step=step), _wk_holds(tank=litres * 0.999, step=step)) for step, litres in ((15, 168.75), (30, 337.5))]
R.check("a house is refused where the reserve is all its comfort band, and a tank where the most drawn in one step is more than it holds down to the tap's need",
        _wk_band == ("", "house_cools_too_fast") and _wk_tank == [("", "tank_empties_in_a_step")] * 2, f"{_wk_band} {_wk_tank}")
_wk_small = _wk_day(9.52, max_electrical_power=1.0), _wk_day(9.48, max_electrical_power=1.0)
R.check("a pump is too small where the day asks more than twice what it can draw", _wk_small == ("", "pump_too_small"), f"{_wk_small}")
_wk_caps = {}
for _wk_clamp in (True, False):
    _wk_held_to = {"config": {"clamp_planned_levels": _wk_clamp}}
    _wk_caps[_wk_clamp] = [
        _wk_why(limits=_wk_capped(_WK_LEVEL - 0.01), **_wk_held_to), _wk_why(limits=_wk_capped(_WK_LEVEL), **_wk_held_to), _wk_why(**_wk_held_to),
        _wk_why({"heat_pump_min_power": 0.1}, limits=_wk_capped(0.12), **_wk_held_to),
        _wk_why({"heat_pump_min_power": 0.1}, limits=_wk_capped(0.15), **_wk_held_to),
        _wk_why(limits={"off_steps": _WK_OFF}, **_wk_held_to),
        _wk_why(limits={"off_steps": _WK_OFF, **_wk_capped(0.5)}, **_wk_held_to)]
R.check(
    "one step capped 0.01 kW under the lowest level is refused by that name, at the level it is admitted, and so with no cap; a pump "
    "that runs lower is held to 0.15 kW; an Off window answers for itself and before a cap",
    all(got == ["power_cap_under_lowest_level", "", "", "power_cap_under_lowest_level", "", "quiet_hours", "quiet_hours"] for got in _wk_caps.values()),
    f"{_wk_caps}",
)
_WK_NIGHT = (_WK_T >= 22) | (_WK_T < 6)
_wk_night = {"power_caps_extra": np.where(_WK_NIGHT, 2.5, 5.0)}
_wk_silent = _wk_solve(_wk_case(limits=_wk_night), _wk.LEAST_UNITS)
_wk_total = np.add(_wk_silent.power_schedule, _wk_silent.dhw_power_schedule)
R.check(
    "silent windows over the lowest level are admitted, and the minimum budget keeps their cap in every silent step",
    _wk_why(limits=_wk_night) == "" and np.isfinite(_wk_total).all() and float(np.max(_wk_total[_WK_NIGHT])) <= 2.5 + 1e-9
    and float(np.max(_wk_total)) > 0.0 and _wk_silent.dhw_breach_cost == 0.0,
    f"{float(np.max(_wk_total[_WK_NIGHT])):.3f} kW, miss {_wk_silent.dhw_breach_cost}",
)
_wk_never = _wk.Pace(300000.0, 60.0)
_wk_waits = []
for _wk_kills in (1, 2, 3, 4, 5):
    _wk_n = 0
    while _wk.budget(_wk_never._replace(kills=_wk_kills, waited=_wk_n), 30.0, "") is not None:
        _wk_n += 1
    _wk_waits.append(_wk_n)
_wk_fits = _wk.Pace(108000.0, 60.0)  # exactly the deadline
R.check(
    "a full solve that does not fit is tried again after 2, 4, 8, then every 24 hours of shortened plans; one that just fits is trusted "
    "four kills running; an unknown computer starts at 75000 units; the minimum is 18750; a refused house is never asked",
    _wk_waits == [4, 8, 16, 48, 48]
    and [_wk.budget(_wk_fits._replace(kills=k), 30.0, "") for k in (0, 4, 5)] == [None, None, 65536.0]
    and _wk.budget(_wk_fits._replace(need=108001.0, kills=1), 30.0, "") == 65536.0
    and _wk.budget(_wk.Pace(kills=1, row=1), 30.0, "") == 75000.0 and _wk.budget(_wk_never._replace(kills=2, row=2), 30.0, "") == 18750.0
    and _wk.budget(_wk.Pace(30000.0, 60.0, 1, 1), 30.0, "") == 18750.0 and _wk.budget(_wk.Pace(100000.0, 60.0, 1, 1), 30.0, "") == 50000.0
    and _wk.budget(_wk_never._replace(kills=2, row=2), 30.0, "quiet_hours") is None
    and _wk.after_timeout(_wk.Pace(kills=1, row=1, waited=3), None) == _wk.Pace(kills=2, row=2)
    and _wk.after_timeout(_wk.Pace(kills=1, waited=3), 65536.0) == _wk.Pace(kills=1, row=2, waited=3)
    and _wk.after_solve(_wk.Pace(1.0, 1.0, 3, 1, 9), None, 600.0, 10.0) == _wk.Pace(600.0, 60.0)
    and _wk.after_solve(_wk.Pace(1.0, 1.0, 3, 1, 9), 18750.0, 600.0, 10.0) == _wk.Pace(1.0, 60.0, 3, 0, 10),
    f"{_wk_waits}",
)
sys.exit(R.close("FEATURE CHECKS (PLAN SEAM)"))
import sys as _z
print('SLICE_DONE',R.__dict__.keys())
