"""Feature checks of the model seam (tests/features_<seam>.py, R11-OWNER-FEATURES-SPLIT).

    PYTHONPATH=tests/hastub python tests/features_model.py

The frozen feature script takes no new span and no new line
(dev/audit/harnesses/features_freeze.py). A span whose production modules
are mostly the model seam's runs here instead, in its own process.

The first span is R11-OUTSIDE-COP-SOURCE part 1 (outside request #4002 by
Markus8510). It prices a user performance map, outdoor x supply -> COP, through
``thermal_model``'s COP law and its batch twin. It also covers the options
flow's refusal of a malformed map, and the learned COP scale's restart when
the law moves.

The second span is R11-OUTSIDE-HYBRID-SOURCE part 1 (outside request #4001 by
Markus8510): a priced second heat source lifting the valve's flow in series,
through thermal_model's step, trajectories and batch.

The third and fourth are R11-OWNER-FLOW-METER-HEAT-P2: the house circuit's
meter at the replay's emitter node, its options-flow slots, sysid's measured
heat, and the coordinator's wiring of each.

The fifth is R11-OUTSIDE-HYBRID-SOURCE-P3 part 3a (#4001, Markus8510): the
hybrid source's freeze rows, its two switches, their store and availability.
"""

from __future__ import annotations

import ast

import asyncio

import io

import itertools

import math

import sys

import tokenize

from dataclasses import astuple, replace

from datetime import UTC, datetime, timedelta

from pathlib import Path

from types import SimpleNamespace

from unittest import mock

import numpy as np

from harness import record_owner, LEARNERS_CODE, learners_of, FakeEntry, FakeHass, FakeState, Results, learn_lower, lower_split, with_rows

from heatpump_optimizer import const as _tr_const

from heatpump_optimizer import battery as _tr_bat

from heatpump_optimizer import config_flow as _tr_cf

from heatpump_optimizer import cop_law as _cm_law

from heatpump_optimizer import entry_config as _tr_ec

from heatpump_optimizer import dhw_planner as _tr_dp

from heatpump_optimizer import mixing_valve as _tr_mv

from heatpump_optimizer import optimizer as _tr_opt

from heatpump_optimizer import sysid as _tr_sysid

from heatpump_optimizer import thermal_model as _tr_tm

from heatpump_optimizer import valve_store as _tr_vs

from heatpump_optimizer import zone_groups as _tr_zg  # noqa: E402

from heatpump_optimizer import zone_physics as _tr_zp  # noqa: E402

from plants import nzone_substeps_of, patch_direct_excess, valve_monotone_dt, zone_arrays_of  # noqa: E402

from heatpump_optimizer.dhw_learning import DhwProfileLearner as _TrLearner

from heatpump_optimizer import sensor as _cm_sensor

from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord

from heatpump_optimizer.coordinator import _publish_params as _cm_publish

from heatpump_optimizer.drift import Cusum

from homeassistant.helpers import storage as _cm_storage

from homeassistant.util import dt as _tr_dt

from heatpump_optimizer.thermal_model import ThermalModel as _CmTM, ThermalParameters as _CmTP, ThermalState

R = Results("Feature modules: the model seam")

from dataclasses import replace as _br_replace

from heatpump_optimizer import inputs as _br_inputs

from heatpump_optimizer import off_restore as _br_restore

from heatpump_optimizer import sysid as _br_sysid

from heatpump_optimizer import thermal_model as _br_tm

import asyncio as _asyncio

from plants import (  # the shared fixture plants, not local copies
    _BrSwap,
    _R9F13_NOW,
    _br_answer,
    _br_cfg,
    _br_min,
    _br_rads,
    _br_slab,
    _br_tables,
)

from heatpump_optimizer import comfort_learning as _sm_cl  # noqa: E402

from heatpump_optimizer import curve_learning as _sm_cu  # noqa: E402

from heatpump_optimizer import defrost as _sm_df  # noqa: E402

from heatpump_optimizer import dhw_learning as _sm_dl  # noqa: E402

from heatpump_optimizer import presets as _sm_pr  # noqa: E402

from heatpump_optimizer import emitters as _sm_em  # noqa: E402

_CM_TEXT = "-7 2 7\n35 2.0 3.0 4.0\n55 1.5 2.2 3.0\n"

def _cm_model(text=_CM_TEXT, defrost=True, **fields):
    params = _CmTP.from_config({"heat_pump_cop_map": text, "heat_pump_cop_map_includes_defrost": defrost})
    return _CmTM(replace(params, **fields))

from heatpump_optimizer.thermal_model import delivered_heat_kw as _cm_dhk  # noqa: E402

import asyncio as _nl_aio  # noqa: E402

from datetime import datetime as _NlDatetime, timedelta  # noqa: E402

from harness import UTC as _NL_UTC  # noqa: E402

from plants import _t2_coord  # noqa: E402

from homeassistant.util import dt as _nl_dt  # noqa: E402

from heatpump_optimizer import coordinator as _nl_cm  # noqa: E402

from heatpump_optimizer import rooms as _nl_rooms  # noqa: E402

from heatpump_optimizer.const import CONF_ROOM_TEMPERATURE_ENTITIES as _NL_KEY  # noqa: E402

from heatpump_optimizer.optimizer import OptimizationResult as _NlResult  # noqa: E402

from heatpump_optimizer.thermal_model import ThermalState as _NlState  # noqa: E402

from heatpump_optimizer import sysid as _nl_sysid  # noqa: E402

from heatpump_optimizer import thermal_model as _nl_tm  # noqa: E402

from heatpump_optimizer.snapshots import BIAS_TRIP_DAYS as _NL_TRIP  # noqa: E402

from heatpump_optimizer import mixing_valve as _mv  # noqa: E402

from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402

import math as _hy_math  # noqa: E402

from dataclasses import replace as _hy_replace  # noqa: E402

from heatpump_optimizer import valve_store as _hy_vs  # noqa: E402

from heatpump_optimizer.thermal_model import WeatherSeries as _hy_WS  # noqa: E402

from heatpump_optimizer import const as _ze_const  # noqa: E402

from heatpump_optimizer import presets as _ze_presets  # noqa: E402

from heatpump_optimizer import topology as _ze_topo  # noqa: E402

from heatpump_optimizer import zone_physics as _tr_zp  # noqa: E402

from harness import FakeState as _ClsState  # noqa: E402

from heatpump_optimizer.curve_learning import BIAS_MIN as _CLS_BIAS_MIN  # noqa: E402

from heatpump_optimizer import diagnosis as _dg_mod  # noqa: E402

import copy as _rts_copy  # noqa: E402

import json as _rts_json  # noqa: E402

import pickle as _rts_pickle  # noqa: E402

import re as _rts_re  # noqa: E402

from heatpump_optimizer import draw_range as _rts_dr  # noqa: E402

from heatpump_optimizer.thermal_model import ThermalParameters as _rts_plant  # noqa: E402

from plants import _CP_PROBE_CFG, _CP_T0, _cp_cfg, _CpOnCfg  # noqa: E402

import heatpump_optimizer.optimizer as _wf_mod  # noqa: E402

import heatpump_optimizer.thermal_model as _wf_tm  # noqa: E402

from heatpump_optimizer.dhw_planner import DhwPlanner as _WfPlanner  # noqa: E402

from plants import (  # noqa: E402
    _wf_mk,
    _WF_START,
    _WF_SC,
    solve_inputs,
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

from heatpump_optimizer import thermal_model as _hm_tm  # noqa: E402

from heatpump_optimizer import valve_store as _hm_vs  # noqa: E402

from heatpump_optimizer import zone_physics as _hm_zp  # noqa: E402

from heatpump_optimizer import flow_meter as _hm_fm  # noqa: E402

from heatpump_optimizer import sysid as _hm_sysid  # noqa: E402

from heatpump_optimizer import const as _hm_c  # noqa: E402

from heatpump_optimizer.inputs import InputReader as _hm_Reader  # noqa: E402

from harness import FakeState, minutes_ago  # noqa: E402

from heatpump_optimizer import accuracy as _hm_acc  # noqa: E402

import asyncio as _hm_aio  # noqa: E402

from harness import FakeEntry as _HmEntry, FakeHass as _HmHass  # noqa: E402

from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _HmCoord  # noqa: E402

import logging as _hm_logging  # noqa: E402

from heatpump_optimizer import coordinator as _hw_cm  # noqa: E402

from plants import _t2_coord as _hw_coord  # noqa: E402

from harness import FakeState  # noqa: E402

from heatpump_optimizer import boost as _hy_boost  # noqa: E402

from heatpump_optimizer import coordinator as _hy_cm  # noqa: E402

from heatpump_optimizer import hybrid_source as _hy  # noqa: E402

from heatpump_optimizer import pump_mode as _hy_pm  # noqa: E402

from heatpump_optimizer import learning_freeze as _hy_lf  # noqa: E402

from heatpump_optimizer import switch as _hy_sw  # noqa: E402

from heatpump_optimizer.const import CONF_DHW_TEMP_ENTITY as _HY_DHW_KEY  # noqa: E402

import json  # noqa: E402

import math  # noqa: E402

from heatpump_optimizer import const as _hb_c  # noqa: E402

from heatpump_optimizer.thermal_model import ThermalState as _HbState  # noqa: E402

from heatpump_optimizer import valve_store as _hy_vs  # noqa: E402

from heatpump_optimizer.wood_fuel import wood_furnace_on as _hb_wood_on  # noqa: E402

import copy as _tl_copy  # noqa: E402

from heatpump_optimizer import coordinator as _tl_cm  # noqa: E402

from harness import FakeState as _TlState  # noqa: E402

from heatpump_optimizer.fabric_learning import (  # noqa: E402
    LOWER_ZONE_CARRIED as _tl_carried_set,
    carried_lower_zone as _tl_carried,
    opening_lower_interval as _tl_opening,
    slab_prior as _tl_slab_prior,
)

from heatpump_optimizer import accuracy as _nc_acc  # noqa: E402

from heatpump_optimizer import heat_energy as _nc_he  # noqa: E402

from heatpump_optimizer import hybrid_source as _nc_hs  # noqa: E402

from heatpump_optimizer import learning_freeze as _nc_lf  # noqa: E402

from heatpump_optimizer import (  # noqa: E402
    flow_lift as _p3c_fl,
    optimizer as _p3c_opt,
    thermal_model as _p3c_tm,
    wood_fuel as _p3c_wf,
)

from heatpump_optimizer.coordinator import _ctx_of as _p3c_ctx  # noqa: E402

from heatpump_optimizer import heat_price as _hpr  # noqa: E402

from heatpump_optimizer import wood_fuel as _r12_wf  # noqa: E402

from types import SimpleNamespace as _NS_P6  # noqa: E402

from heatpump_optimizer.plan_step import plan_step_start as _p3c_pss  # noqa: E402

from heatpump_optimizer import coordinator as _rs_coord_mod  # noqa: E402

from heatpump_optimizer import room_source as _rs_plan_mod  # noqa: E402

from heatpump_optimizer.thermal_model import ThermalState as _RsTS  # noqa: E402

from heatpump_optimizer.wood_fuel import wood_furnace_on as _rs_wood_on  # noqa: E402

from contextlib import suppress as _rh_suppress  # noqa: E402

from heatpump_optimizer import flow_lift as _tt_fl, thermal_model as _tt_tm  # noqa: E402

from heatpump_optimizer import valve_store as _tt_vs  # noqa: E402

from heatpump_optimizer import flow_meter as _tt_fm  # noqa: E402

from plants import _dhw_ctx as _tt_ctx  # noqa: E402

from heatpump_optimizer import valve_store as _tc_vs  # noqa: E402

from heatpump_optimizer import flow_lift as _tc_fl  # noqa: E402

from types import SimpleNamespace as _TcNs  # noqa: E402

import numpy as _hpo_np  # noqa: E402

from heatpump_optimizer import dhw_planner as _hpo_dp, heat_price as _hpo_hp  # noqa: E402

from heatpump_optimizer import optimizer as _hpo_opt, thermal_model as _hpo_tm  # noqa: E402

from copy import copy as _kb_copy  # noqa: E402

import json as _w3_json  # noqa: E402

import logging as _w3_logging  # noqa: E402

from heatpump_optimizer import heat_curve as _w3_hc  # noqa: E402

from homeassistant.helpers.storage import _DISK as _w3_disk  # noqa: E402

import logging as _r12_log  # noqa: E402

from unittest import mock as _r12_mock  # noqa: E402

from homeassistant.helpers import storage as _r12_storage  # noqa: E402

from homeassistant.util import dt as _r12_dt  # noqa: E402

from heatpump_optimizer import coordinator as _r12_co  # noqa: E402

from heatpump_optimizer import fabric_learning as _r12_fl  # noqa: E402

from heatpump_optimizer import sysid as _r12_sid_mod  # noqa: E402

from heatpump_optimizer.const import (  # noqa: E402
    CONF_INDOOR_TEMP_ENTITY as _R12_INDOOR,
    CONF_OUTDOOR_TEMP_ENTITY as _R12_OUTDOOR,
)

from heatpump_optimizer.thermal_model import (  # noqa: E402
    ThermalModel as _R12TM,
    ThermalParameters as _R12TP,
)

from dataclasses import replace as _r12_replace  # noqa: E402

from heatpump_optimizer import zone_groups as _r12_zg  # noqa: E402

import subprocess as _pm_subprocess  # noqa: E402

import json as _dg_json  # noqa: E402

import logging as _dg_logging  # noqa: E402

from heatpump_optimizer import defrost as _dg_mod  # noqa: E402

from heatpump_optimizer import dhw_learning as _cs_dhwl  # noqa: E402

from homeassistant.util import dt as _cs_dt  # noqa: E402

from heatpump_optimizer import (  # noqa: E402
    battery as _pl_bat,
    coordinator as _pl_coord,
    cop_law as _pl_cop,
    dhw_charges as _pl_dc,
    dhw_planner as _pl_dp,
    optimizer as _pl_opt,
    presets as _pl_pre,
    scenario_savings as _pl_sav,
    sysid as _pl_sid,
)

from datetime import datetime as _pl_dt, timezone as _pl_tz  # noqa: E402

_cb_p = _hm_tm.ThermalParameters.from_config({
    "mixing_valve_mode": "manual", "buffer_tank_volume": 100.0, "buffer_max_temperature": 70.0,
    "dhw_enabled": True, "combi_store": "layered",
    "dhw_inlet_temperature": 10.0, "tank_room_temperature": 15.0,
})

_cs_st = _hm_tm.ThermalState(
    room_temperature=21.0, slab_temperature=24.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
    buffer_tank_temperature=45.0, dhw_temperature=45.0, outdoor_temperature=0.0)

from heatpump_optimizer import whatif as _fs_whatif  # noqa: E402

from heatpump_optimizer.price_model import known_prices_for as _fs_known  # noqa: E402

_cl_m = _hm_tm.ThermalModel(replace(_cb_p, min_electrical_power=1.0, max_electrical_power=5.0, cop_partload_derate=0.2, dhw_charge_below=0.7))

_cl_w = _hm_tm.WeatherSeries(outdoor_temps=np.zeros(1))

_cl_got = _cl_m.simulate_trajectory_with_dhw(_cs_st, np.array([1.4]), np.array([3.0]), _cl_w, dhw_draw_rates=np.ones(1))[5][1]

from profiles import solve_inputs as _lx_inputs  # noqa: E402

from datetime import datetime as _ps_dt  # noqa: E402

from heatpump_optimizer import const as _ps_const, thermal_model as _ps_tm  # noqa: E402

from heatpump_optimizer.optimizer import HeatPumpOptimizer as _PsOpt, OptimizationConfig as _PsOptCfg  # noqa: E402

from profiles import solve_inputs as _ps_inputs  # noqa: E402

from heatpump_optimizer import zone_learning as _hb_zl  # noqa: E402

from heatpump_optimizer import const as _hd_const  # noqa: E402

from heatpump_optimizer.thermal_model import ThermalParameters as _HdParams  # noqa: E402

from datetime import datetime as _hd_dt  # noqa: E402

from heatpump_optimizer import dhw_schedule as _hd_sched  # noqa: E402

import asyncio as _md_aio  # noqa: E402

from datetime import date as _md_date  # noqa: E402

from types import SimpleNamespace as _MdNs  # noqa: E402

from unittest import mock as _md_mock  # noqa: E402

from harness import FakeEntry as _MdEntry  # noqa: E402

from heatpump_optimizer import const as _md_const  # noqa: E402

from heatpump_optimizer.optimizer import OptimizationConfig  # noqa: E402

from heatpump_optimizer import away as _md_away  # noqa: E402

from heatpump_optimizer import coordinator as _md_coord  # noqa: E402

from profiles import house as _rk_house, prices as _rk_prices  # noqa: E402

from heatpump_optimizer import optimizer as _dsp_om  # noqa: E402

from heatpump_optimizer.optimizer import HeatPumpOptimizer as _DspOpt  # noqa: E402

from heatpump_optimizer.optimizer import IdleContext as _rsp_context  # noqa: E402

from heatpump_optimizer.optimizer import OptimizationConfig as _DspCfg  # noqa: E402

from heatpump_optimizer.optimizer import classify_space_steps as _rsp_classify  # noqa: E402

from heatpump_optimizer.slot_drivers import WeatherOutlook as _rsp_outlook  # noqa: E402

from heatpump_optimizer.thermal_model import ThermalModel as _DspTM  # noqa: E402

from heatpump_optimizer.thermal_model import ThermalParameters as _DspTP  # noqa: E402

from homeassistant.util import dt as _sa_dt  # noqa: E402

from plants import _hp_coord, plan_views_of  # noqa: E402

from plants import _hp_replace  # noqa: E402

from plants import _hp_solve  # noqa: E402

from heatpump_optimizer import coordinator as _r12m_cm  # noqa: E402

from plants import _LC_DATA as _r12m_LC  # noqa: E402

import asyncio as _r12m_aio  # noqa: E402

import logging as _r12m_log  # noqa: E402

from heatpump_optimizer import accuracy as _r12m_acc  # noqa: E402

from heatpump_optimizer import ledger as _r12m_ledger  # noqa: E402

from heatpump_optimizer import narrative as _r12m_nar  # noqa: E402

from dataclasses import replace as _pl_replace  # noqa: E402

from plants import _dhw_ctx as _pl_ctx  # noqa: E402

from heatpump_optimizer import dhw_planner as _pl_dp  # noqa: E402

from heatpump_optimizer.thermal_model import ThermalModel as _PlModel, ThermalParameters as _PlParams  # noqa: E402

import inspect as _bl_inspect  # noqa: E402

from profiles import house as _bl_house, prices as _bl_prices, solve_inputs as _bl_inputs  # noqa: E402

from heatpump_optimizer import dhw_charges as _bl_dc  # noqa: E402

from heatpump_optimizer import optimizer as _bl_om  # noqa: E402

from heatpump_optimizer import thermal_model as _bl_tm  # noqa: E402

from plants import _BL_N, _BL_START, _BL_STATE, _bl_build, _bl_hours, _bl_params, _bl_planner  # noqa: E402

import plants as _ed_plants  # noqa: E402

from heatpump_optimizer import dhw_planner as _ed_dp  # noqa: E402

import plant_cells as _pf_pc  # noqa: E402

from plant_cells import cell_plant as _pf_plant, cell_state as _pf_state  # noqa: E402

from heatpump_optimizer import thermal_model as _pf_tm, valve_store as _pf_vs  # noqa: E402

from heatpump_optimizer import config_flow as _pf_cf, const as _pf_c  # noqa: E402

from heatpump_optimizer import optimizer as _mf_opt  # noqa: E402

from heatpump_optimizer.zone_groups import ZoneGroupSpec as _mf_group  # noqa: E402

from heatpump_optimizer.comfort_learning import OverrideEvent as _ov_Event  # noqa: E402

from homeassistant.util import dt as _hd_dt  # noqa: E402

from heatpump_optimizer import const as _hd_const  # noqa: E402

from heatpump_optimizer import coordinator as _hd_cm  # noqa: E402

from heatpump_optimizer import learning_freeze as _hd_lf  # noqa: E402

from homeassistant.helpers import storage as _sr_storage  # noqa: E402

from heatpump_optimizer import button as _sr_button  # noqa: E402

from heatpump_optimizer import const as _sr_const  # noqa: E402

from heatpump_optimizer import coordinator as _sr_cm  # noqa: E402

from heatpump_optimizer import sysid as _sr_sysid  # noqa: E402

from heatpump_optimizer.comfort_learning import ComfortLearner as _qp_Learner  # noqa: E402

from heatpump_optimizer.accuracy import (  # noqa: E402
    AccuracyTracker as _a3_Tracker,
    plan_promise as _a3_plan_promise,
)

from heatpump_optimizer.accuracy import (  # noqa: E402
    AccuracySample as _rp_Sample,
    AccuracyTracker as _rp_Tracker,
)

from heatpump_optimizer import store_schema as _rp_store  # noqa: E402

from homeassistant.util import dt as _rp_dt  # noqa: E402

from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _rp_Coord  # noqa: E402

import asyncio as _la_aio  # noqa: E402

import json as _la_json  # noqa: E402

from datetime import datetime as _la_datetime, timedelta as _la_td, timezone as _la_tz  # noqa: E402

from pathlib import Path as _la_Path  # noqa: E402

from itertools import product as _la_product  # noqa: E402

from types import SimpleNamespace as _la_ns  # noqa: E402

from unittest import mock as _la_mock  # noqa: E402

from homeassistant.util import dt as _la_dt  # noqa: E402

from harness import FakeEntry as _la_Entry, FakeHass as _la_Hass  # noqa: E402

from heatpump_optimizer import (  # noqa: E402
    accuracy as _la_acc, boost as _la_boost, const as _la_c, coordinator as _la_cm, curve_learning as _la_cl, duty_switch as _la_ds,
    fabric_learning as _la_fab, flow_lift as _la_fl, heat_energy as _la_he, learning_freeze as _la_lf, ledger as _la_led, pump_signals as _la_ps,
    room_source as _la_rs, thermal_model as _la_tm)

from heatpump_optimizer import flow_lift as _co_fl  # noqa: E402

import random as _zl_random  # noqa: E402

from harness import set_lower_split  # noqa: E402

from homeassistant.util import dt as _zl_dt  # noqa: E402

from heatpump_optimizer import coordinator as _zl_cm  # noqa: E402

from heatpump_optimizer import zone_learning as _zl  # noqa: E402

import math as _sf_math  # noqa: E402

from dataclasses import replace as _sf_replace  # noqa: E402

from harness import FakeState as _sf_state  # noqa: E402

from heatpump_optimizer import fabric_learning as _sf_fl, sysid as _sf_sid  # noqa: E402

import json as _json  # noqa: E402

from heatpump_optimizer import fabric_learning as _zk_fl  # noqa: E402

from heatpump_optimizer import room_history as _zk_rh  # noqa: E402

from heatpump_optimizer import zone_groups as _zk_zg  # noqa: E402

from heatpump_optimizer import zone_learning as _zk_zl  # noqa: E402

from heatpump_optimizer.rooms import RoomReading as _ZkRoom  # noqa: E402

from heatpump_optimizer import coordinator as _zk_cm, learner_progress as _zk_lp  # noqa: E402

from unittest import mock as _zk_mock  # noqa: E402

from homeassistant.util import dt as _zk_dt  # noqa: E402

from heatpump_optimizer import tariff as _bt_tar  # noqa: E402

import asyncio as _asyncio  # noqa: E402

import copy as _xi_copy  # noqa: E402

import inspect as _xi_inspect  # noqa: E402

from unittest import mock as _xi_mock  # noqa: E402

from homeassistant.util import dt as _ca_dt  # noqa: E402

import plants as _xi_pl  # noqa: E402

from heatpump_optimizer import coordinator as _xi_co  # noqa: E402

from heatpump_optimizer import draw_range as _mr_dr  # noqa: E402

from heatpump_optimizer import early_cutoff as _xi_ec  # noqa: E402

from heatpump_optimizer import sysid as _sw_sid  # noqa: E402

import math as _oe_math

from dataclasses import replace as _oe_replace

from types import SimpleNamespace as _oe_ns

import numpy as _oe_np

import importlib.util as _oe_ilu

from pathlib import Path as _oe_Path

from heatpump_optimizer import const as _oe_c, emitters as _oe_em, mixing_valve as _oe_mv

from heatpump_optimizer import sysid as _oe_sys, valve_store as _oe_vs

from heatpump_optimizer.thermal_model import ThermalModel as _oe_Model, ThermalParameters as _oe_P, ThermalState as _oe_State

from heatpump_optimizer.zone_groups import legacy_zone_groups as _oe_groups_of

from heatpump_optimizer.flow_lift import curve_supply_temp as _oe_curve

from datetime import datetime as _oy_datetime, timezone as _oy_tz

from heatpump_optimizer import emitter_learning as _oy_el

from heatpump_optimizer import emitters as _oy_em

from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _oy_Coord

from heatpump_optimizer.diagnostics import _VIEWS as _oy_views

from heatpump_optimizer import heat_energy as _oy_he  # noqa: E402

from heatpump_optimizer.external_heat import wood_surplus_k as _oy_surplus

import itertools as _fl_it

from heatpump_optimizer import presets as _fl_pre, valve_store as _fl_vs, zone_groups as _fl_zg

from heatpump_optimizer.thermal_model import WeatherSeries as _fl_W

from heatpump_optimizer import battery as _sh_bat

from profiles import solve_inputs as _sh_inputs

from heatpump_optimizer import coordinator as _sh_cm, slab_keep as _sh_keep, topology as _sh_topo

from homeassistant.helpers import storage as _sh_disk

from homeassistant.util import dt as _sh_dt

from heatpump_optimizer import away as _sh_away, diagnosis as _sh_dg  # noqa: E402

from heatpump_optimizer import emitter_learning as _p3_el  # noqa: E402

from types import SimpleNamespace as _sp_ns  # noqa: E402

from heatpump_optimizer.dhw_learning import setpoint_sweep as _sp_sweep  # noqa: E402

from heatpump_optimizer.thermal_model import ThermalParameters as _SpParams  # noqa: E402

from heatpump_optimizer.drift import stored_instant as _rd_instant  # noqa: E402

from heatpump_optimizer.price_model import known_prices_for as _rd_known  # noqa: E402

from heatpump_optimizer.thermal_model import learner_unmetered as _rd_unmetered  # noqa: E402

from heatpump_optimizer import valve_store as _p4_vs  # noqa: E402

from heatpump_optimizer.batchmath import rounded_hinge as _tkc_hinge  # noqa: E402

from heatpump_optimizer.flow_lift import FlowCurveBias as _nf_Bias  # noqa: E402

from heatpump_optimizer.thermal_model import learner_newton_step as _nf_step  # noqa: E402

from heatpump_optimizer import fabric_learning as _jg  # noqa: E402

from heatpump_optimizer.const import INTERNAL_GAINS_MAX_FACTOR as _JG_FACTOR  # noqa: E402

import math as _tm2_math  # noqa: E402

from heatpump_optimizer import thermal_model as _tm2_mod  # noqa: E402

from heatpump_optimizer import coordinator as _oy_cm, frost_hold as _oy_fh, inputs as _oy_inp, pump_arbiter as _oy_pa, thermal_learning as _oy_tl

from heatpump_optimizer.const import CONF_BUFFER_TANK_TEMP_ENTITY as _oy_buf_key

import asyncio as _fr_aio  # noqa: E402

import dataclasses as _fr_dc  # noqa: E402

import math as _fr_math  # noqa: E402

from types import SimpleNamespace as _fr_NS  # noqa: E402

from heatpump_optimizer import slab_seed as _fr_seed  # noqa: E402

from heatpump_optimizer import config_flow as _fr_cf  # noqa: E402

from heatpump_optimizer import presets as _fr_presets  # noqa: E402

from heatpump_optimizer.thermal_model import ThermalParameters as _fr_TP  # noqa: E402

from heatpump_optimizer.zone_groups import ZoneGroupSpec as _fr_ZoneGroupSpec  # noqa: E402

import json as _le_json

from types import SimpleNamespace as _le_ns

from homeassistant.helpers import storage as _le_disk

from heatpump_optimizer import dhw_learning as _le_dl

import json as _le_json

from types import SimpleNamespace as _le_ns

from heatpump_optimizer import learning_freeze as _sp_lf  # noqa: E402

from heatpump_optimizer import zone_groups as _oe_zg  # noqa: E402

from heatpump_optimizer import emitters as _be_em  # noqa: E402

from heatpump_optimizer.optimizer import OptimizationConfig as _BeCfg, HeatPumpOptimizer as _BeOpt  # noqa: E402

from profiles import solve_inputs as _BeInputs  # noqa: E402

from datetime import datetime as _be_dt  # noqa: E402

from heatpump_optimizer.thermal_model import WeatherSeries as _R3Weather  # noqa: E402

from heatpump_optimizer import heat_energy as _m8_he  # noqa: E402

from heatpump_optimizer import thermal_learning as _m8_tl  # noqa: E402

import dataclasses as _oe_dc  # noqa: E402

from heatpump_optimizer import config_flow as _oe_cf  # noqa: E402

from heatpump_optimizer import services as _oe_svc  # noqa: E402

from heatpump_optimizer.entry_config import EntryConfig as _oe_cfg  # noqa: E402

import warnings as _b1_warnings  # noqa: E402

from heatpump_optimizer import valve_store as _b1_vs  # noqa: E402

from heatpump_optimizer import zone_groups as _b1_zg  # noqa: E402

import heatpump_optimizer.const as _cl_const  # noqa: E402

import heatpump_optimizer.thermal_model as _cl_tm  # noqa: E402

import heatpump_optimizer.valve_store as _cl_vs  # noqa: E402

import heatpump_optimizer.optimizer as _cl_opt  # noqa: E402

import heatpump_optimizer.coordinator as _cl_coord  # noqa: E402

import heatpump_optimizer.sysid as _cl_sysid  # noqa: E402

import heatpump_optimizer.zone_groups as _cl_zg  # noqa: E402

from heatpump_optimizer.inputs import InputReading as _cl_IR  # noqa: E402

from plants import _SA_T0  # noqa: E402

_cl_active_cfg = {
    "dhw_enabled": True,
    "mixing_valve_mode": "manual",
    "buffer_tank_volume": 500.0,
    "dhw_tank_volume": 200.0,
    "dhw_combi_tank_enabled": True,
    "dhw_combi_tank_type": "internal_coil",
    "combi_dhw_effectiveness": 0.85,
    "combi_potable_volume_l": 30.0,
    "dhw_setpoint": 45.0,
    "dhw_min_temperature": 40.0,
    "buffer_max_temperature": 60.0,
}

_cl_has_mig = hasattr(_cl_tm, "store_as_two_tanks")

if not _cl_has_mig:
    R.check("store_as_two_tanks exists and migrates active combi store (Option 1B)", False, "missing store_as_two_tanks")
else:
    _cl_mig = _cl_tm.store_as_two_tanks(_cl_active_cfg)
    _cl_mig2 = _cl_tm.store_as_two_tanks(_cl_mig)
    _cl_p = _cl_tm.ThermalParameters.from_config(_cl_mig)
    R.check(
        "active combi migrates to unasked planned as layered (share 0), volumes sum to store + potable, idempotent (Option 1B)",
        _cl_mig.get("combi_store") == "unasked"
        and "dhw_combi_tank_enabled" not in _cl_mig
        and _cl_mig.get("dhw_combi_tank_type") == "internal_coil"
        and _cl_p.one_store is True
        and _cl_p.dhw_charge_below == 0.0
        and abs((_cl_p.buffer_tank_volume + _cl_p.dhw_tank_volume) - 530.0) < 1e-9
        and _cl_mig["dhw_cooling_rate"] == _cl_mig["buffer_cooling_rate"]
        and _cl_mig2 == _cl_mig,
        f"mig={_cl_mig.get('combi_store')} share={_cl_p.dhw_charge_below} sum={_cl_p.buffer_tank_volume + _cl_p.dhw_tank_volume}",
    )
    _cl_tit = _cl_tm.store_as_two_tanks({**_cl_active_cfg, "dhw_combi_tank_type": "tank_in_tank"})
    _cl_ptit = _cl_tm.ThermalParameters.from_config(_cl_tit)
    R.check(
        "tank_in_tank migrates to tank_in_tank with share 0 and lower probe unread",
        _cl_tit.get("combi_store") == "tank_in_tank"
        and "dhw_combi_tank_type" not in _cl_tit
        and _cl_ptit.one_store is True
        and _cl_ptit.dhw_charge_below == 0.0
        and _cl_ptit.combi_read_lower_probe is False,
        f"store={_cl_tit.get('combi_store')} share={_cl_ptit.dhw_charge_below} lower={_cl_ptit.combi_read_lower_probe}",
    )
    _cl_inact_cfg = {**_cl_active_cfg, "mixing_valve_mode": "none"}
    _cl_inact = _cl_tm.store_as_two_tanks(_cl_inact_cfg)
    R.check(
        "inactive combi migration drops old flag and keeps equal ThermalParameters",
        "dhw_combi_tank_enabled" not in _cl_inact
        and "combi_store" not in _cl_inact
        and _cl_tm.ThermalParameters.from_config(_cl_inact) == _cl_tm.ThermalParameters.from_config(_cl_inact_cfg),
        f"inact={_cl_inact.get('combi_store')}",
    )
    # Space charge leaves hot-water temperature unchanged
    _cl_m = _cl_tm.ThermalModel(_cl_p)
    _cl_s0 = _cl_tm.ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=0.0, dhw_temperature=50.0, buffer_tank_temperature=30.0)
    _cl_w = _cl_tm.WeatherSeries(outdoor_temps=np.zeros(4))
    _cl_a = _cl_m.simulate_trajectory_with_dhw(_cl_s0, np.full(4, 2.0), np.zeros(4), _cl_w)
    _cl_b = _cl_m.simulate_trajectory_with_dhw(_cl_s0, np.zeros(4), np.zeros(4), _cl_w)
    R.check(
        "a space charge leaves the combi upper hot-water temperature unchanged",
        np.allclose(_cl_a[4], _cl_b[4]) and _cl_a[5][-1] > _cl_b[5][-1],
        f"dhw_diff={float(np.max(np.abs(_cl_a[4] - _cl_b[4]))):.6f} buf_gain={_cl_a[5][-1] - _cl_b[5][-1]:.3f}",
    )

    # F4: from_config guards
    _cl_guard_nv = _cl_tm.ThermalParameters.from_config({**_cl_mig, "mixing_valve_mode": "none"})
    _cl_guard_sm = _cl_tm.ThermalParameters.from_config({**_cl_mig, "buffer_tank_volume": 40.0, "dhw_tank_volume": 40.0})
    _cl_guard_off = _cl_tm.ThermalParameters.from_config({**_cl_mig, "dhw_enabled": False})
    _cl_guard_wc = _cl_tm.ThermalParameters.from_config({**_cl_mig, "two_zone_mode": "on", "wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.wt", "dhw_wood_coil_enabled": True})
    _cl_guard_s1 = _cl_tm.ThermalParameters.from_config({**_cl_mig, "combi_charge_below": 1.0})
    _cl_no_eps = {k: v for k, v in _cl_mig.items() if k != "combi_dhw_effectiveness"}
    _cl_guard_eps = _cl_tm.ThermalParameters.from_config(_cl_no_eps)
    R.check(
        "from_config guards one_store, clamps share < 1.0, and defaults unset effectiveness to 0.85 (F4)",
        not _cl_guard_nv.one_store and not _cl_guard_sm.one_store and not _cl_guard_off.one_store and not _cl_guard_wc.one_store
        and 0.0 <= _cl_guard_s1.dhw_charge_below < 1.0
        and abs(_cl_guard_eps.dhw_effectiveness - _cl_const.DEFAULT_COMBI_DHW_EFFECTIVENESS) < 1e-9,
        f"nv={_cl_guard_nv.one_store} sm={_cl_guard_sm.one_store} off={_cl_guard_off.one_store} wc={_cl_guard_wc.one_store} s1={_cl_guard_s1.dhw_charge_below} eps={_cl_guard_eps.dhw_effectiveness}",
    )

    # F2 & heat path with wood tank modelled and share 0.7
    _cl_up = _cl_tm.ThermalParameters.from_config({
        **_cl_mig, "two_zone_mode": "on", "combi_store": "uniform", "combi_charge_below": 0.7,
        "wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.wt",
    })
    _cl_um = _cl_tm.ThermalModel(_cl_up)
    _cl_us = _cl_tm.ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=0.0, dhw_temperature=45.0, buffer_tank_temperature=30.0, wood_tank_temperature=45.0)
    _cl_uw = _cl_tm.WeatherSeries(outdoor_temps=np.zeros(8), external_heat_kw=np.full(8, 0.8), dhw_alone=True)
    _cl_sp, _cl_hw = np.full(8, 0.3), np.array([1.5] + [0.0] * 7)
    _cl_jt = _cl_um.simulate_trajectory_with_dhw(_cl_us, _cl_sp, _cl_hw, _cl_uw)
    _cl_ji = _cl_um.simulate_trajectory_with_dhw(_cl_us, _cl_sp, np.zeros(8), _cl_uw)
    _cl_heat_below = _cl_tm.charge_below_kw(_cl_up, _cl_tm.dhw_charge_kw(_cl_um, 45.0, 1.5, 0.0, None, 1.5)) * 0.25
    _cl_gain = (_cl_jt[5][1] - _cl_ji[5][1]) * __import__('heatpump_optimizer.emitters', fromlist=['buffer_capacity']).buffer_capacity(_cl_up)
    _cl_wood_d = abs(_cl_jt[6][1] - _cl_ji[6][1]) if _cl_jt[6] is not None else 0.0
    _cl_plan_w = _cl_opt._with_dhw_power(_cl_uw, _cl_hw, _cl_um)
    _cl_sc = _cl_um.simulate_trajectory(_cl_us, _cl_sp, _cl_plan_w)
    _cl_bt = _cl_um.simulate_trajectory_batch(_cl_us, np.stack([_cl_sp, np.zeros(8)]), _cl_plan_w)
    R.check(
        "share 0.7 with wood tank modelled warms buffer and never wood tank across joint, scalar and batch walks",
        _cl_up.two_tank_modelled and abs(_cl_gain - _cl_heat_below) < 0.02 * _cl_heat_below and _cl_wood_d < 1e-9
        and float(np.abs(_cl_sc[4] - _cl_bt["buffer"][0]).max()) < 1e-6
        and float(np.abs(_cl_sc[6] - _cl_bt["wood"][0]).max()) < 1e-6,
        f"heat={_cl_heat_below:.3f} gain={_cl_gain:.3f} wood_d={_cl_wood_d}",
    )

    # Multi-zone groups (2 and 3)
    _cl_z_ok = True
    for _cl_ng in (2, 3):
        _cl_groups = tuple(_cl_zg.ZoneGroupSpec(str(k), str(k), **({"emitter_kind": "slab", "slab_mass_kwh_per_k": 4.0, "slab_transfer_kw_per_k": 0.5} if k == 0 else {})) for k in range(_cl_ng))
        _cl_zp = _cl_tm.ThermalParameters(zone_groups=_cl_groups, zone_loss_ratios=(1.0,) * _cl_ng, mixing_valve_mode="manual", buffer_tank_volume=300.0, dhw_enabled=True, dhw_tank_volume=300.0, one_store=True, dhw_effectiveness=0.85, dhw_charge_below=0.7)
        _cl_zm = _cl_tm.ThermalModel(_cl_zp)
        _cl_zs = _cl_tm.ThermalState(buffer_tank_temperature=30.0, dhw_temperature=45.0)
        _cl_za = _cl_tm.WeatherSeries(outdoor_temps=np.zeros(8), dhw_alone=True)
        _cl_ja = _cl_zm.simulate_trajectory_with_dhw(_cl_zs, np.full(8, 0.5), _cl_hw, _cl_za)[5][1]
        _cl_jb = _cl_zm.simulate_trajectory_with_dhw(_cl_zs, np.full(8, 0.5), np.zeros(8), _cl_za)[5][1]
        _cl_zh = _cl_tm.charge_below_kw(_cl_zp, _cl_tm.dhw_charge_kw(_cl_zm, 45.0, 1.5, 0.0, None, 1.5)) * 0.25
        _cl_zpw = _cl_opt._with_dhw_power(_cl_za, _cl_hw, _cl_zm)
        _cl_zb = _cl_zm.simulate_trajectory_batch(_cl_zs, np.stack([np.full(8, 0.5), np.full(8, 0.5)]), _cl_zpw)["buffer"][0][1]
        _cl_z0 = _cl_zm.simulate_trajectory_batch(_cl_zs, np.stack([np.full(8, 0.5), np.full(8, 0.5)]), _cl_za)["buffer"][0][1]
        _cl_z_ok = _cl_z_ok and abs((_cl_ja - _cl_jb) * __import__('heatpump_optimizer.emitters', fromlist=['buffer_capacity']).buffer_capacity(_cl_zp) - _cl_zh) < 0.02 * _cl_zh and abs((_cl_zb - _cl_z0) * __import__('heatpump_optimizer.emitters', fromlist=['buffer_capacity']).buffer_capacity(_cl_zp) - float(_cl_zpw.store_below_kw[0]) * 0.25) < 0.02 * float(_cl_zpw.store_below_kw[0]) * 0.25
    R.check("share 0.7 warms buffer in 2- and 3-group joint and batch walks", _cl_z_ok)

    # F2b: buffer_charged clamps at buffer_max_temp AND pump_max_outlet_c without dragging hotter tank down
    _cl_cp = _cl_tm.ThermalParameters(buffer_tank_volume=265.0, dhw_enabled=True, dhw_tank_volume=265.0, mixing_valve_mode="manual", buffer_max_temp=60.0, pump_max_outlet_c=50.0, one_store=True, dhw_charge_below=0.7)
    _cl_t_bmax, _cl_r_bmax = _cl_vs.buffer_charged(_cl_cp, 60.0, 5.0, 0.25)
    _cl_t_pmax, _cl_r_pmax = _cl_vs.buffer_charged(_cl_cp, 52.0, 5.0, 0.25)
    _cl_t_mid, _cl_r_mid = _cl_vs.buffer_charged(_cl_cp, 49.5, 10.0, 0.25)
    _cl_t_tiny, _cl_r_tiny = _cl_vs.buffer_charged(_cl_cp, 40.0, 5.0, 0.0)
    R.check(
        "buffer_charged refuses heat at buffer_max_temp and pump_max_outlet_c, never drags hotter tank down, guards dt=0 (F2b)",
        _cl_t_bmax == 60.0 and abs(_cl_r_bmax - 5.0) < 1e-9
        and _cl_t_pmax == 52.0 and abs(_cl_r_pmax - 5.0) < 1e-9
        and abs(_cl_t_mid - 50.0) < 1e-9 and _cl_r_mid > 0.0
        and _cl_t_tiny == 40.0 and _cl_r_tiny >= 0.0,
        f"bmax=({_cl_t_bmax},{_cl_r_bmax}) pmax=({_cl_t_pmax},{_cl_r_pmax}) mid=({_cl_t_mid},{_cl_r_mid}) tiny=({_cl_t_tiny},{_cl_r_tiny})",
    )

    # F2a/F2c: store_below_kw refusal booked on _step_store_below_refused, NOT space buffer_refused
    _cl_rp = _cl_tm.ThermalParameters(buffer_tank_volume=265.0, dhw_enabled=True, dhw_tank_volume=265.0, mixing_valve_mode="manual", buffer_max_temp=60.0, one_store=True, dhw_effectiveness=0.85, dhw_charge_below=0.7)
    _cl_rm = _cl_tm.ThermalModel(_cl_rp)
    _cl_rs = _cl_tm.ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=0.0, dhw_temperature=45.0, buffer_tank_temperature=60.0)
    _cl_rw = _cl_tm.WeatherSeries(outdoor_temps=np.zeros(4), store_below_kw=np.array([20.0, 0.0, 0.0, 0.0]))
    _cl_rt = _cl_rm.simulate_trajectory(_cl_rs, np.zeros(4), _cl_rw)
    _cl_rm.simulate_trajectory_with_dhw(_cl_rs, np.zeros(4), np.array([1.5, 0.0, 0.0, 0.0]), _cl_tm.WeatherSeries(outdoor_temps=np.zeros(4), dhw_alone=True))
    R.check(
        "store_below_kw refusal is booked separately and does not inflate space buffer_refused (F2a, F2c)",
        float(_cl_rt[5][0]) == 0.0 and float(_cl_rm._last_store_below_refused[0]) > 3.9 and float(_cl_rm._step_store_below_refused) >= 0.0,
        f"space_refused={float(_cl_rt[5][0])} below_refused={float(_cl_rm._last_store_below_refused[0])}",
    )

    # F3: _with_dhw_power uses tank minimum (not tap minimum) and passes level_kw; pump limited to setpoint still > 0
    _cl_st_p = _cl_tm.ThermalParameters(dhw_enabled=True, dhw_tank_volume=265.0, buffer_tank_volume=265.0, mixing_valve_mode="manual", one_store=True, dhw_effectiveness=0.75, dhw_charge_below=0.7, dhw_setpoint=45.0, dhw_min_temp=40.0, buffer_max_temp=60.0)
    _cl_st_m = _cl_tm.ThermalModel(_cl_st_p)
    _cl_st_pw = _cl_opt._with_dhw_power(_cl_tm.WeatherSeries(outdoor_temps=np.zeros(4), dhw_alone=True), np.array([1.5, 0.0, 0.0, 0.0]), _cl_st_m)
    _cl_want_tc = 0.5 * (_cl_st_p.dhw_store.store_temp_for_tap(_cl_st_p.dhw_min_temp) + _cl_st_p.dhw_max_temp)
    _cl_want_b = _cl_tm.charge_below_kw(_cl_st_p, _cl_tm.dhw_charge_kw(_cl_st_m, _cl_want_tc, 1.5, 0.0, None, 1.5))
    _cl_lim_p = _cl_tm.ThermalParameters(dhw_enabled=True, dhw_tank_volume=265.0, buffer_tank_volume=265.0, mixing_valve_mode="manual", one_store=True, dhw_effectiveness=0.85, dhw_charge_below=0.7, dhw_setpoint=45.0, dhw_min_temp=40.0, buffer_max_temp=60.0, pump_max_outlet_c=50.0)
    _cl_lim_pw = _cl_opt._with_dhw_power(_cl_tm.WeatherSeries(outdoor_temps=np.zeros(4), dhw_alone=True), np.array([1.5, 0.0, 0.0, 0.0]), _cl_tm.ThermalModel(_cl_lim_p))
    R.check(
        "_with_dhw_power reads at tank minimum (F3) and stays > 0 on a pump limited to the set-point",
        abs(float(_cl_st_pw.store_below_kw[0]) - _cl_want_b) < 1e-9 and float(_cl_lim_pw.store_below_kw[0]) > 0.0,
        f"got={float(_cl_st_pw.store_below_kw[0]):.6f} want={_cl_want_b:.6f} lim={float(_cl_lim_pw.store_below_kw[0]):.3f}",
    )

    # Set-point separation (N2-N4)
    _cl_sc1 = _cl_tm.ThermalParameters(dhw_enabled=True, dhw_tank_volume=300.0, buffer_tank_volume=300.0, buffer_max_temp=60.0, one_store=True, dhw_effectiveness=0.85, dhw_setpoint=45.0, dhw_min_temp=40.0)
    _cl_sc2 = _cl_tm.ThermalParameters(dhw_enabled=True, dhw_tank_volume=300.0, buffer_tank_volume=300.0, buffer_max_temp=60.0, one_store=True, dhw_effectiveness=0.75, dhw_setpoint=45.0, dhw_min_temp=40.0)
    _cl_sc3 = _cl_tm.ThermalParameters(dhw_enabled=True, dhw_tank_volume=300.0, buffer_tank_volume=300.0, buffer_max_temp=70.0, one_store=True, dhw_effectiveness=0.85, dhw_setpoint=55.0, dhw_min_temp=50.0, dhw_legionella_enabled=True, dhw_legionella_temp=60.0, dhw_combi_legionella_force=True)
    _cl_sc4 = _cl_tm.ThermalParameters(dhw_enabled=True, dhw_tank_volume=300.0, buffer_tank_volume=300.0, buffer_max_temp=60.0, one_store=True, dhw_effectiveness=1.0, dhw_setpoint=65.0, dhw_min_temp=45.0, pump_max_outlet_c=55.0)
    R.check(
        "dhw_tank_setpoint holds tap margin, caps at store/pump limits, and cycle never drops below everyday tank temp",
        abs(_cl_sc1.dhw_tank_setpoint - 50.0) < 0.05 and abs(_cl_sc1.dhw_max_temp - 50.0) < 0.05
        and abs(_cl_sc2.dhw_tank_setpoint - 55.33) < 0.05 and abs(_cl_sc2.dhw_max_temp - 55.33) < 0.05
        and _cl_sc3.dhw_cycle_temp is not None and _cl_sc3.dhw_cycle_temp >= _cl_sc3.dhw_tank_setpoint
        and abs(_cl_sc4.dhw_tank_setpoint - 55.0) < 1e-9,
        f"sc1={_cl_sc1.dhw_tank_setpoint:.2f} sc2={_cl_sc2.dhw_tank_setpoint:.2f} sc3={_cl_sc3.dhw_cycle_temp} sc4={_cl_sc4.dhw_tank_setpoint:.2f}",
    )

    # AST allowlist for dhw_setpoint reads (design §3, F11)
    _cl_allowed_sp = {
        ("thermal_model.py", "dhw_draw_power"),
        ("thermal_model.py", "dhw_tank_setpoint"),
        ("thermal_model.py", "apply_dhw_coil"),
        ("dhw_planner.py", "_dhw_planner_draws"),
        ("dhw_learning.py", "setpoint_sweep"),
        ("coordinator.py", "_dhw_payload"),
        ("coordinator.py", "_dhw_view"),
        ("config_flow.py", "_plumbing_errors"),
        ("services.py", "handle_set_thermal_params"),
        ("legionella_notices.py", "ceiling"),
        ("comfort_band.py", "combi_store_needs"),
    }
    _cl_bad_sp = []
    for _cl_f in sorted((_cl_const.__file__ and Path(_cl_const.__file__).parent).glob("*.py")):
        _cl_tree = ast.parse(_cl_f.read_text())
        for _cl_fn in ast.walk(_cl_tree):
            if isinstance(_cl_fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for _cl_n in ast.walk(_cl_fn):
                    if isinstance(_cl_n, ast.Attribute) and _cl_n.attr == "dhw_setpoint":
                        _cl_v = _cl_n.value
                        if (isinstance(_cl_v, ast.Name) and _cl_v.id in ("p", "params", "self")) or (isinstance(_cl_v, ast.Attribute) and _cl_v.attr in ("params", "thermal_params")):
                            if (_cl_f.name, _cl_fn.name) not in _cl_allowed_sp:
                                _cl_bad_sp.append(f"{_cl_f.name}:{_cl_fn.name}:{_cl_n.lineno}")
    R.check("every dhw_setpoint read in production is on the tap-number allowlist (design §3, F11)", not _cl_bad_sp, f"{_cl_bad_sp}")

    # F1: tank_levels across all 4 combi answers and all 5 probe shapes
    _cl_plan = SimpleNamespace(
        dhw_temp_trajectory=[51.0, 52.0], buffer_temp_trajectory=[31.0, 32.0],
        timestamps=[_SA_T0, _SA_T0 + timedelta(minutes=15)],
    )
    _cl_probes = {
        "two": (_cl_IR("dhw", "sensor.top", 48.0), _cl_IR("buf", "sensor.low", 33.0)),
        "top_only": (_cl_IR("dhw", "sensor.top", 48.0), _cl_IR("buf", None, None)),
        "buf_only": (_cl_IR("dhw", None, None), _cl_IR("buf", "sensor.low", 33.0)),
        "same": (_cl_IR("dhw", "sensor.mid", 44.0), _cl_IR("buf", "sensor.mid", 44.0)),
        "none": (_cl_IR("dhw", None, None), _cl_IR("buf", None, None)),
    }
    def _cl_levels(*args, **kw):
        return tuple(_cl_coord.tank_levels(*args, **kw)[:2])

    _cl_tl_bad = {}
    for _cl_ans, _cl_want_low in (("layered", True), ("unasked", True), ("uniform", False), ("tank_in_tank", False)):
        _cl_ap = _cl_tm.ThermalParameters.from_config({**_cl_mig, "combi_store": _cl_ans})
        _cl_two = _cl_levels(_cl_ap.one_store, *_cl_probes["two"], _cl_plan, _SA_T0, read_lower=_cl_ap.combi_read_lower_probe)
        _cl_top = _cl_levels(_cl_ap.one_store, *_cl_probes["top_only"], _cl_plan, _SA_T0, read_lower=_cl_ap.combi_read_lower_probe)
        _cl_buf = _cl_levels(_cl_ap.one_store, *_cl_probes["buf_only"], _cl_plan, _SA_T0, read_lower=_cl_ap.combi_read_lower_probe)
        _cl_same = _cl_levels(_cl_ap.one_store, *_cl_probes["same"], _cl_plan, _SA_T0, read_lower=_cl_ap.combi_read_lower_probe)
        _cl_none = _cl_levels(_cl_ap.one_store, *_cl_probes["none"], _cl_plan, _SA_T0, read_lower=_cl_ap.combi_read_lower_probe)
        _cl_got = (_cl_two, _cl_top, _cl_buf, _cl_same, _cl_none)
        _cl_wanted = ((48.0, 33.0 if _cl_want_low else 31.0), (48.0, 31.0), (33.0, 31.0), (44.0, 31.0), (51.0, 31.0))
        if _cl_got != _cl_wanted:
            _cl_tl_bad[_cl_ans] = _cl_got
    R.check("tank_levels covers all 4 combi answers x 5 probe shapes (F1, Option 1B)", not _cl_tl_bad, f"{_cl_tl_bad}")

    # F5: buffer_room_temp consistency across both halves of one combi shell
    _cl_amb_on = _cl_tm.ThermalParameters(dhw_enabled=True, dhw_tank_volume=265.0, buffer_tank_volume=265.0, mixing_valve_mode="manual", one_store=True, tank_room_temp=20.0, buffer_room_current=8.0)
    _cl_amb_off = _cl_tm.ThermalParameters(dhw_enabled=True, dhw_tank_volume=265.0, buffer_tank_volume=265.0, mixing_valve_mode="manual", one_store=False, tank_room_temp=20.0, buffer_room_current=8.0)
    R.check(
        "one_store puts both halves of the shell in buffer_room_temp; separate tanks stay on tank_room_temp (F5)",
        _cl_amb_on.dhw_store.ambient_c == 8.0 and _cl_amb_off.dhw_store.ambient_c == 20.0,
        f"on={_cl_amb_on.dhw_store.ambient_c} off={_cl_amb_off.dhw_store.ambient_c}",
    )

    # F10: replay isolation (replay_step and _valve_drive ignore dhw_charge_below)
    from heatpump_optimizer import thermal_learning as _cl_tl

    _cl_p0 = _cl_tm.ThermalParameters.from_config({**_cl_mig, "combi_store": "layered", "combi_charge_below": 0.0})
    _cl_p7 = _cl_tm.ThermalParameters.from_config({**_cl_mig, "combi_store": "uniform", "combi_charge_below": 0.7})
    _cl_rs0 = _cl_tm.ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=0.0, dhw_temperature=45.0, buffer_tank_temperature=30.0)
    _cl_rep0 = _cl_tl.replay_step(_cl_tm.ThermalModel(_cl_p0), _cl_rs0, 1.5, 0.0, (0.0, 0.0), 0.25, 12.0, None)
    _cl_rep7 = _cl_tl.replay_step(_cl_tm.ThermalModel(_cl_p7), _cl_rs0, 1.5, 0.0, (0.0, 0.0), 0.25, 12.0, None)
    _cl_vd0 = _cl_sysid._valve_drive(_cl_tm.ThermalModel(_cl_p0), _cl_rs0, 3.0, 0.0, 0.25)
    _cl_vd7 = _cl_sysid._valve_drive(_cl_tm.ThermalModel(_cl_p7), _cl_rs0, 3.0, 0.0, 0.25)
    R.check(
        "replay_step and _valve_drive ignore combi dhw_charge_below=0.7 (F10)",
        _cl_rep0 == _cl_rep7 and _cl_vd0 == _cl_vd7,
    )

    # F6: _dhw_setpoint_sweep hides advice on one_store
    _cl_adv_c = _cl_coord.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data={"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"}))
    _cl_adv_c._prices = [1.0] * 96
    _cl_adv_c._ctx = replace(_cl_adv_c._ctx, _thermal_params=_cl_p)
    R.check(
        "_dhw_setpoint_sweep returns empty dict on one_store (F6)",
        _cl_adv_c._dhw_setpoint_sweep(1.0) == {},
        f"got={_cl_adv_c._dhw_setpoint_sweep(1.0)}",
    )

import asyncio as _clr_aio

from unittest import mock as _clr_mock

from heatpump_optimizer import const as _clr_c

from plants import _ct_params as _cr_ct_params, _t2_coord as _cr_t2_coord  # noqa: E402

from profiles import solve_inputs as _cr_solve_inputs  # noqa: E402

from heatpump_optimizer import heat_energy as _cr_he  # noqa: E402

from heatpump_optimizer.accuracy import AccuracySample as _cr_AccuracySample  # noqa: E402

from heatpump_optimizer.heat_energy import Segment as _cr_Segment  # noqa: E402

from heatpump_optimizer.optimizer import HeatPumpOptimizer as _cr_Opt, OptimizationConfig as _cr_Cfg  # noqa: E402

from heatpump_optimizer.thermal_model import ThermalModel as _cr_TM, ThermalState as _cr_TS  # noqa: E402

import copy as _mw_copy  # noqa: E402

from heatpump_optimizer import zone_physics as _hm_zp  # noqa: E402

from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig  # noqa: E402

from profiles import solve_inputs  # noqa: E402

from heatpump_optimizer import dhw_charges as _r12_dc  # noqa: E402

from heatpump_optimizer import dhw_planner as _gwy_dp  # noqa: E402

R.section("R13-COP-LEARNER: the efficiency is learned on the heat ask and asked at the store the heat enters")

from heatpump_optimizer import accuracy as _cl_acc, draw_range as _cl_dr, plan_echo as _cl_pe  # noqa: E402

from heatpump_optimizer import external_heat as _cl_eh  # noqa: E402

from heatpump_optimizer import pump_signals as _cl_ps  # noqa: E402

from heatpump_optimizer.thermal_model import delivered_heat_kw as _cl_heat, probe_install as _cl_probe, pump_heat_now_kw as _cl_now  # noqa: E402

_CL_T0 = datetime(2026, 1, 5, tzinfo=UTC)

def _cl_run(heat_led, gain, cycles, coord=None, scatter=0.0, **config):
    """A plan that re-prices its ask on the learned COP each half hour, and a pump that delivers the heat
    (``heat_led``) or draws the power it is asked for, its meter off by ``gain``. Returns the coordinator and the scales."""
    if coord is None:
        coord = _t2_coord(**{"dhw_enabled": False, "heat_pump_power_entity": "sensor.kw", **config})
    learner, rng, path = learners_of(coord), np.random.default_rng(5), []
    for i in range(cycles):
        ask = rng.uniform(5.0, 14.0) / coord._thermal_model.compute_cop(8.0)
        drawn = gain * (ask * learner.cop_scale if heat_led else ask) * math.exp(scatter * rng.standard_normal())
        coord._current_state = ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=8.0)
        coord._current_action, coord._measured_power = {"power": ask, "dhw_power": 0.0}, drawn
        with mock.patch.object(_tr_dt, "now", lambda i=i: _CL_T0 + timedelta(minutes=30 * i)):
            _cl_dr.fold(coord._accuracy.draw, drawn, (ask, 0.0), coord._thermal_params, frozen=False, distorted=False, defrost=False)
            learner._learn_cop(coord._accuracy.draw)
        path.append(learner.cop_scale)
    return coord, path

def _cl_end(coord):
    learner = learners_of(coord)
    return round(learner.cop_scale, 3), learner.cop_samples, learner.measured_cop.refusal

_cl_power = {gain: _cl_run(False, gain, 700) for gain in (0.9, 0.98, 1.1)}

R.check("a pump that draws the power it is asked for walks the COP scale no further than 55 % and ends at the configured one, "
        "its intervals refused from then on, whatever its meter's gain (#5133)",
        all(_cl_end(c)[::2] == (1.0, "draw_off_ask") and max(abs(math.log(v)) for v in path) < math.log(1.55) for c, path in _cl_power.values()),
        f"{ {g: (_cl_end(c), round(max(p), 3), round(min(p), 3)) for g, (c, p) in _cl_power.items()} }")

_cl_hz = _cl_run(False, 0.95, 60, compressor_freq_entity="number.hz", freq_control_mode="control")

R.check("where the plan writes the compressor's frequency it is an echo from the first interval: nothing folds",
        _cl_end(_cl_hz[0]) == (1.0, 0, "draw_off_ask") and set(_cl_hz[1]) == {1.0}, f"{_cl_end(_cl_hz[0])}")

_cl_led = {g: _cl_run(True, g, 400) for g in (0.65, 0.9, 1.1, 1.6)}

R.check("a pump that delivers the heat learns its true scale, near or far, on the intervals it always did (control)",
        {g: _cl_end(c) for g, (c, _) in _cl_led.items()} == {0.65: (1.538, 254, None), 0.9: (1.111, 400, None), 1.1: (0.909, 400, None), 1.6: (0.625, 287, None)},
        f"{ {g: _cl_end(c) for g, (c, _) in _cl_led.items()} }")

def _cl_from(scale, cycles=300, heat_led=False, gain=0.95):
    coord = _t2_coord(dhw_enabled=False, heat_pump_power_entity="sensor.kw")
    learners_of(coord)._apply_cop_scale(scale)
    return _cl_end(_cl_run(heat_led, gain, cycles, coord)[0])[0]

R.check("a scale an earlier release walked to a clamp, or near one, comes back to the configured one; a true scale at the clamp is found again",
        [_cl_from(s, 400) for s in (1.6, 1.55, 1.5, 1.4, 1.3)] + [_cl_from(s, 400, gain=1.05) for s in (0.5, 0.55, 0.6)] == [1.0] * 8 and _cl_from(1.6, 400, True, 0.55) == 1.6,
        f"{[_cl_from(s, 400) for s in (1.6, 1.55, 1.5, 1.4, 1.3)]} {[_cl_from(s, 400, gain=1.05) for s in (0.5, 0.55, 0.6)]} {_cl_from(1.6, 400, True, 0.55)}")

_cl_swap = {name: _cl_end(_cl_run(b, g, 800, _cl_run(not b, was, 400)[0])[0])[0] for name, b, was, g in (
    ("to heat", True, 0.95, 1.25), ("to heat, far off", True, 0.95, 1.25 ** 2), ("to power", False, 1.25, 0.95))}

R.check("a pump or a control replaced is found out both ways: one that delivers the heat learns its true scale, one that echoes brings the configured one back",
        _cl_swap == {"to heat": 0.8, "to heat, far off": 0.64, "to power": 1.0}, f"{_cl_swap}")

_cl_noisy = [_cl_end(_cl_run(True, 1.54, 500, scatter=s)[0])[0] for s in (0.1, 0.2)]

R.check("a draw that scatters by 10 or 20 % from interval to interval does not hide that it answers", all(abs(v - 0.65) < 0.06 for v in _cl_noisy), f"{_cl_noisy}")

_cl_gated = _cl_run(True, 1.4, 500, scatter=0.3)[1]

R.check("... nor of 30 %, where the fold's own gates keep the draws near the ask: the watch reads every interval, and never puts the configured scale back",
        not any(now == 1.0 != was for was, now in zip(_cl_gated, _cl_gated[1:])) and abs(_cl_gated[-1] - 1 / 1.4) < 0.06, f"{_cl_gated[-1]}")

_cl_plain, _cl_writes = _cl_probe({}), _cl_probe({"compressor_freq_entity": "number.hz", "freq_control_mode": "control"})

def _cl_take(watch, read_scale, in_force, asked, drawn, top=6.0, install=_cl_plain):
    """One interval as a cycle hands it over, what was owed before it paid; whether nothing may fold after it."""
    watch.restore_due = False
    watch.feed(read_scale, in_force, asked, drawn, top, install)
    return watch.holds(install)

def _cl_fed(watch, rows, install=_cl_plain):
    return [_cl_take(watch, scale, scale, 2.0, 2.0 * ratio, install=install) for scale, ratio in rows]

def _cl_walk(ratio, steps=200, begin=1.0, reach=1.5, answer=0.0):
    """Scales rising evenly from ``begin`` to ``reach`` times it, the ratio answering a share of the walk."""
    return [(begin * reach ** (i / steps), ratio * reach ** (answer * i / steps)) for i in range(steps + 1)]

_cl_shares = {a: any(_cl_fed(_cl_pe.PlanEcho(), _cl_walk(0.95, answer=a))) for a in (0.0, 0.3, 0.7, 1.0)}

R.check("the draw answered where its share of the ask moved with the walk, however near the ask it is",
        _cl_shares == {0.0: True, 0.3: True, 0.7: False, 1.0: False} and any(_cl_fed(_cl_pe.PlanEcho(), _cl_walk(0.999))), f"{_cl_shares}")

_cl_step = [(0.74 * math.exp(0.4 * i / 200), 0.74 / 1.15 * math.exp(0.4 * i / 200)) for i in range(201)]

R.check("a pump whose true efficiency steps, and whose walk then brings the share back to where it was, is no echo",
        not any(_cl_fed(_cl_pe.PlanEcho(), [(0.74, 1.0)] * 48 + _cl_step)) and not any(_cl_fed(_cl_pe.PlanEcho(), [(1.35, 1.0)] * 48 + [(s, 1.0) for s in (1.0,) * 200])))

_cl_first = _cl_pe.PlanEcho()

_cl_still = _cl_fed(_cl_first, [(1.0, 0.95)] * 24)

_cl_short = [any(_cl_fed(_cl_pe.PlanEcho(), _cl_walk(0.95, 200, 1.0, r) + [(r, 0.95)] * 200)) for r in (1.33, 1.43)]

R.check("the walk begins once 24 intervals stand for it and is judged at 35 %",
        (_cl_still, _cl_first.began, _cl_short) == ([False] * 24, 0.0, [False, True])
        and _cl_fed(_cl_pe.PlanEcho(), [(1.0, 0.95)] * 23) == [False] * 23, f"{_cl_first} {_cl_short}")

_cl_found = _cl_pe.PlanEcho()

_cl_fed(_cl_found, _cl_walk(0.95))

_cl_found_at, _cl_found.restore_due = _cl_found.echo, False

_cl_stays = _cl_fed(_cl_found, [(1.0, 0.95)] * 50), _cl_found.restore_due

_cl_again = _cl_fed(_cl_found, [(1.4, 0.95)]), _cl_found.restore_due

_cl_found.restore_due = False

_cl_leaves = _cl_fed(_cl_found, [(1.0, 0.8)] * 24)

R.check("the finding stands while the ratio does, owes the configured scale again where another is put back, and is void once the ratio has left it by 7 %",
        _cl_stays[0] == [True] * 50 and _cl_again == ([True], True) and _cl_leaves[0] and not _cl_leaves[-1] and _cl_found.echo is None, f"{_cl_found_at} {_cl_leaves}")

_cl_bound = [_cl_pe.PlanEcho(scale=s, ratio=r, rows=n, began=0.0)
             for s, r, n in ((0.3, -0.02, 25), (0.299, -0.02, 25), (0.3, 0.12, 25), (0.3, 0.121, 25), (-0.3, 0.02, 25), (-0.3, -0.19, 25), (0.25, 0.1249, 24), (0.25, 0.125, 24))]

_cl_bound = [(w._judge(), w.echo is not None)[1] for w in _cl_bound]

_cl_met = [_cl_pe.PlanEcho(scale=0.47, rows=rows, began=0.47 - walked, reseeded=again)
           for walked, rows, again in ((0.151, 25, False), (0.149, 25, False), (0.149, 25, True), (0.0, 24, True), (-0.1, 24, True))]

_cl_met = [(w._judge(), w.restore_due, w.echo is not None, w.reseeded)[1:] for w in _cl_met]

_cl_drew = next(d for d in (1.0 + k / 64 for k in range(1, 64)) if math.log(d) - (math.log(d) - 0.07) == 0.07)

R.check("the bounds are inclusive: a walk of 0.3, a share 0.12 from where it stood, one that left the finding by 0.07; "
        "at a clamp a walk of 0.15 is judged, a shorter one sends the scale back, once, and 24 intervals there are judged, at half the step",
        _cl_bound == [True, False, True, False, True, False, True, False]
        and _cl_met == [(True, True, False), (True, False, True), (False, False, True), (False, False, True), (True, True, True)]
        and _cl_take(_cl_pe.PlanEcho(ratio=math.log(_cl_drew), rows=24, echo=math.log(_cl_drew) - 0.07), 1.0, 1.0, 1.0, _cl_drew), f"{_cl_bound} {_cl_met}")

_cl_hand = [_cl_pe.PlanEcho() for _ in range(3)]

_cl_set = [_cl_fed(w, [(1.0, 0.95)] * 30 + [(s, 0.95)]) and w.rows for w, s in zip(_cl_hand, (math.exp(0.061), math.exp(0.059), math.exp(-0.061)))]

R.check("a scale another hand set starts the watch over; no fold moves it that far", _cl_set == [1, 31, 1], f"{_cl_set}")

_cl_clamped, _cl_heats = _cl_pe.PlanEcho(), _cl_pe.PlanEcho()

_cl_back = [_cl_fed(w, [(1.6, 0.95)] * 24 + [(1.0, r)] * 24 + [(1.6, 0.95)] * 60) for w, r in ((_cl_clamped, 0.95), (_cl_heats, 0.95 / 1.6))]

R.check("a scale first read at a clamp goes back to the configured one, and the step tells: an echo where the share stands, never again where it went along",
        _cl_back[0] == [False] * 23 + [True] + [False] * 23 + [True] * 61 and _cl_back[1] == [False] * 23 + [True] + [False] * 84
        and (_cl_clamped.reseeded, _cl_heats.reseeded, _cl_heats.echo) == (True, True, None), f"{_cl_clamped} {_cl_heats}")

_cl_lost = _cl_pe.PlanEcho()

_cl_fed(_cl_lost, [(1.0, 1.0)] * 30 + [(1.0, 0.8)] * 60)

_cl_top = [_cl_pe.PlanEcho(echo=e) for e in (None, -0.32)]

R.check("a share that leaves both the place it began at and the one the walk takes it to begins the walk again, on clean means; a draw at the pump's maximum is no word of either",
        abs(_cl_lost.share - math.log(0.8)) < 1e-12 and _cl_lost.rows < 60 and [(_cl_take(w, 1.0, 1.0, 4.0, d, 3.0), w.rows) for w in _cl_top for d in (2.91, 2.9)] == [(False, 0), (False, 1), (True, 0), (True, 1)],
        f"{_cl_lost} {_cl_top}")

_cl_room = [_cl_pe.PlanEcho() for _ in range(2)]

R.check("... asked near it: a full draw on an ask with room for a whole walk above it answered that ask",
        [_cl_take(w, 1.0, 1.0, asked, 2.0, 2.0) or w.rows for w, asked in zip(_cl_room, (1.48, 1.47))] == [0, 1])

_cl_strays = [_cl_pe.PlanEcho(echo=0.0, ratio=0.09, scale=0.0, rows=40, spread=s, reseeded=True) for s in (0.05, 0.04)]

R.check("a finding stands while its share strays by no more than three standard errors of its own scatter, and a void one lets a clamp send the scale back anew",
        [(_cl_take(w, 1.0, 1.0, 1.0, math.exp(0.09)), w.reseeded) for w in _cl_strays] == [(True, True), (False, False)], f"{_cl_strays}")

_cl_held = _cl_pe.PlanEcho(rows=30, last=0.0)

R.check("a held interval, asked at a scale long past, is not another hand's: the scale in force tells",
        not _cl_take(_cl_held, 1.3, 1.0, 2.0, 2.0) and _cl_held.rows == 31 and _cl_held.last == 0.0)

_cl_declared = _cl_pe.PlanEcho()

R.check("where the plan writes the power each interval is an echo and the configured scale is owed once; where heat or a COP is read, none is",
        _cl_fed(_cl_declared, [(1.2, 0.95)], _cl_writes) == [True] and _cl_declared.restore_due
        and not any(_cl_fed(_cl_pe.PlanEcho(), _cl_walk(0.95), _cl_probe({"heat_pump_thermal_power_entity": "sensor.h"}))))

_cl_declared.restore_due = False

_cl_kept = [_cl_pe.PlanEcho.from_dict(json.loads(json.dumps(w.as_dict()))) for w in (_cl_found, _cl_clamped, _cl_declared, _cl_first)]

R.check("... once; and the watch is stored whole, nothing before its first interval, and starts over where a mean does not read",
        _cl_fed(_cl_declared, [(1.2, 0.95)], _cl_writes) == [True] and not _cl_declared.restore_due
        and [w.as_dict() for w in _cl_kept] == [w.as_dict() for w in (_cl_found, _cl_clamped, _cl_pe.PlanEcho(**{**vars(_cl_kept[2])}), _cl_first)]
        and _cl_kept[2].echo is not None and _cl_pe.PlanEcho().as_dict() == {}
        and [_cl_pe.PlanEcho.from_dict(raw) for raw in (None, {"echo": 3}, {"echo": {"scale": 0.1, "ratio": "x", "rows": 5, "last": 0.0, "share": 0.0}})] == [_cl_pe.PlanEcho()] * 3)

_cl_record = _cl_acc.MeasuredCop(echo=_cl_first)

R.check("the record keeps the watch, and has no word of it before there is one",
        _cl_acc.MeasuredCop.from_dict(_cl_record.as_dict()).echo.as_dict() == _cl_first.as_dict() != {} and "echo" not in _cl_acc.MeasuredCop().as_dict())

_cl_takes = []

for _cl_cop, _cl_base in ((3.0, None), (None, None), (3.0, 1.2)):
    _cl_record = _cl_acc.MeasuredCop(probe=_cl_acc.ScaleProbe(base=_cl_base))
    _cl_before = [_cl_record.take(_cl_acc.CopInterval(2.0, 1.0, (_cl_cop, False, None), 1.1, _CL_T0), 1.2, 6.0, _cl_plain) for _ in range(2)]
    _cl_takes.append(([round(v, 9) for v in _cl_before], _cl_record.echo.rows, _cl_record.echo.scale, _cl_record.echo.last))

R.check("each measured interval walks the ratio; the watch reads it at the scale it was asked at, not one of both duties nor one of an experiment on the scale",
        _cl_takes == [([1.0, 0.95], 2, math.log(1.1), math.log(1.2)), ([1.0, 0.95], 0, 0.0, 0.0), ([1.0, 0.95], 0, 0.0, 0.0)], f"{_cl_takes}")

_cl_owed = _cl_acc.MeasuredCop(echo=_cl_pe.PlanEcho(restore_due=True), probe=_cl_acc.ScaleProbe(base=1.2))

R.check("the scale owed is the configured one within the clamps, and the heat-ask probe goes on from it",
        (_cl_owed.owed_scale(lambda: 2.0, _CL_T0), _cl_owed.echo.restore_due, _cl_owed.probe.base, _cl_owed.probe.restore_due) == (1.6, False, 1.6, False))

_cl_carnot = _cm_model("-20 20\n20 7.32 9.99\n80 3.53 5.88\n", cop_flow_carnot=True)

_cl_at = {(o, s): _cl_carnot.compute_cop(o, flow_temp=s) / _cm_law.carnot_cop(s, o) for o in (-25.0, -20.0, 0.0) for s in (40.0, 45.5, 79.0)}

R.check("a map whose every point is under Carnot answers under it between them and past its cold edge (#5274)",
        max(_cl_at.values()) <= 1.0 + 1e-12 and _cl_at[-25.0, 45.5] > 0.999 and _cm_law.carnot_cop(30.5, 30.0) == 303.65 / 0.5, f"{_cl_at}")

_cl_scaled = _cm_model("-7 7\n35 4.5 7.0\n55 3.2 4.3\n", cop_scale=1.6)

R.check("... and under a learned scale: 4.5 x 1.6 at -7 C stands under 7.34, 7.0 x 1.6 at 7 C is cut to 11.01",
        abs(_cl_scaled.compute_cop(-7.0) - 7.2) < 1e-9 and abs(_cl_scaled.compute_cop(7.0) - 308.15 / 28.0) < 1e-9,
        f"{_cl_scaled.compute_cop(-7.0)} {_cl_scaled.compute_cop(7.0)}")

_cl_wild = (np.nan, np.inf, -np.inf)

_cl_hot = _cm_model(cop_flow_carnot=True)

_cl_floor = {(o, f): _cl_hot.compute_cop(o, flow_temp=f) for o, f in [(x, 40.0) for x in _cl_wild] + [(2.0, np.inf), (np.inf, np.inf)]}

R.check("a map asked at a missing or infinite temperature answers the resistive 1.0, as the nameplate does (#5116)",
        set(_cl_floor.values()) == {1.0} and np.array_equal(_cm_law.map_cop(_cl_hot.params.cop_map, 2.0, np.array([35.0, np.nan]), 7.0), [3.0, 1.0]),
        f"{_cl_floor}")

_cl_tables = {t: _cm_law.map_errors(t, "f").get("f") for t in (
    "-10 10\n35 2.0 3.0\n55 3.0 4.0", "-10 10\n35 2.0 3.0\n55 3.0 3.0", "-10 10\n35 3.0 2.0\n55 2.0 1.5", "-10 10\n35 2.0 3.0\n45 2.2 3.2\n55 1.5 2.0")}

R.check("a map whose hottest row beats its coolest in every column is refused as upside down; one column, a colder "
        "column above a warmer and a bump on the way are not",
        list(_cl_tables.values()) == ["cop_map_inverted", None, None, None], f"{_cl_tables}")

_cl_upside = "-10 10\n35 2.0 3.0\n55 3.0 4.0"

R.check("... where it is typed: a map stored before the check prices as it did until it is saved again",
        _cm_law.map_from_config(_cl_upside, True).cop == ((2.0, 3.0), (3.0, 4.0)) and _cm_law.map_from_config("-10 10\n35 9.0 3.0\n55 3.0 9.9", True) is None)

def _cl_house(**config):
    coord = _t2_coord(heat_pump_max_power=6.0, heat_pump_min_power=1.0, buffer_tank_volume=200.0, dhw_tank_volume=200.0, **config)
    coord._current_state = ThermalState(outdoor_temperature=7.0, buffer_tank_temperature=55.0, dhw_temperature=65.0)
    return coord

def _cl_rise(coord, tank, water):
    p = coord._thermal_params
    capacity = p.dhw_store.capacity_kwh_per_c if tank == "dhw" else p.buffer_tank_thermal_mass
    return _cl_heat(p, coord._thermal_model.marginal_cop(7.0, tank, water), 6.0) / capacity

_cl_valve, _cl_direct = _cl_house(mixing_valve_mode="smart_read"), _cl_house(mixing_valve_mode="none")

_cl_plain = _cl_direct._thermal_model.compute_cop(7.0) * 6.0

R.check("the fastest the pump alone can warm a tank is at the COP of that tank's water, and unchanged for a buffer on a direct plant (#5256)",
        _cl_valve._max_pump_rise("buffer") == _cl_rise(_cl_valve, "buffer", 55.0) and _cl_direct._max_pump_rise("dhw") == _cl_rise(_cl_direct, "dhw", 65.0)
        and _cl_valve._max_pump_rise("buffer") < 0.66 * _cl_plain / _cl_valve._thermal_params.buffer_tank_thermal_mass
        and _cl_direct._max_pump_rise("buffer") == _cl_plain / _cl_direct._thermal_params.buffer_tank_thermal_mass)

for _cl_i, (_cl_b, _cl_d) in enumerate(((30.0, 41.0), (55.0, 65.0), (None, None))):
    _cl_valve._external_heat.update(_cl_eh.ExternalHeatObservation(now=_CL_T0 + timedelta(hours=_cl_i), buffer_temp=_cl_b, dhw_temp=_cl_d))
    if _cl_i == 0:
        _cl_first = _cl_valve._max_pump_rise("buffer"), _cl_valve._max_pump_rise("dhw")

R.check("... the water the rise began from: the last reading taken, each tank its own, kept over a reading that failed",
        _cl_first == (_cl_rise(_cl_valve, "buffer", 30.0), _cl_rise(_cl_valve, "dhw", 41.0))
        and (_cl_valve._max_pump_rise("buffer"), _cl_valve._max_pump_rise("dhw")) == (_cl_rise(_cl_valve, "buffer", 55.0), _cl_rise(_cl_valve, "dhw", 65.0)))

_cl_reader = SimpleNamespace(
    read=lambda key: SimpleNamespace(ok_value=47.5 if key == _tr_const.CONF_BUFFER_TANK_TEMP_ENTITY else None, ok=False, value=None, stale=False, problem="not_configured", entity_id=None, age_minutes=None),
    read_bool=lambda *_a, **_k: SimpleNamespace(flag=None), read_state=lambda *_a, **_k: SimpleNamespace(ok=False, text=None))

_cl_pump_alone = _cl_direct._max_pump_rise("dhw")

_cl_beside = []

for _cl_kw in (None, 5.0, 6.0, 9.0):
    _cl_direct._measured_power = _cl_kw
    _cl_beside.append((_cl_direct._max_pump_rise("dhw") - _cl_pump_alone) * _cl_direct._thermal_params.dhw_store.capacity_kwh_per_c)

R.check("... and with it what the meter reads over the pump's maximum: an element beside the pump is the house's own heat",
        [round(v, 9) for v in _cl_beside] == [0.0, 0.0, 0.0, 3.0], f"{_cl_beside}")

R.check("... where a meter would show it; without one, or with the heater said to be off it or the question not answered, the limit is the outdoor temperature's as it was",
        _cl_direct._max_pump_rise("dhw", False) * _cl_direct._thermal_params.dhw_store.capacity_kwh_per_c == _cl_plain + 3.0
        and [_cl_eh.element_metered(c, kw) for c, kw in (({"heater_on_power_meter": "yes"}, 1.0), ({"heater_on_power_meter": "yes"}, None), ({}, 1.0), ({"heater_on_power_meter": "no"}, 1.0))]
        == [True, False, False, False])

_cl_asked = []

for _cl_kw in (2.0, None):
    _cl_told2 = _cl_house(mixing_valve_mode="smart_read", heater_on_power_meter="yes")
    _cl_told2._measured_power = _cl_kw
    with mock.patch.object(_cl_told2, "_max_pump_rise", lambda *at: _cl_asked.append(at)), mock.patch.object(_cl_told2, "_external_heat_override", lambda _reader: None):
        _cl_told2._update_external_heat_detection(_cl_reader)

R.check("... and the detector asks for it so", _cl_asked == [("dhw", True), ("buffer", True), ("dhw", False), ("buffer", False)], f"{_cl_asked}")

def _cl_element(element_kw, ask=3.0, **config):
    coord = _cl_house(heat_pump_power_entity="sensor.kw", dhw_enabled=False, **config)
    coord._current_action, coord._measured_power = {"power": ask, "dhw_power": 0.0}, ask + element_kw
    coord._pump_signals = _cl_ps.PumpSignals(electric_heat=_cl_ps.PumpElectricHeat(backup_heater=element_kw > 0.0))
    p, cop = coord._thermal_params, coord._thermal_model.marginal_cop(7.0, "buffer", 55.0)
    return coord._interval_space_power(), _cl_heat(p, cop, 3.0) + element_kw, p, cop

_cl_derated = ThermalModel(replace(_cl_valve._thermal_params, cop_partload_derate=0.25))

_cl_el = [_cl_element(0.8, mixing_valve_mode=valve, heat_pump_cop_partload_derate=derate) for valve in ("none", "smart_read") for derate in (0.0, 0.25)]

R.check("with the element on, the replay's draw delivers the compressor's heat and the element's, at the buffer's lift and part load (#5257)",
        all(abs(_cl_heat(p, cop, drawn) - heat) < 1e-9 for drawn, heat, p, cop in _cl_el), f"{[(r[0], _cl_heat(r[2], r[3], r[0]), r[1]) for r in _cl_el]}")

R.check("... and with it off the metered draw stands to the bit, a part-load derate entered or not (control)",
        [_cl_element(0.0, mixing_valve_mode="smart_read", heat_pump_cop_partload_derate=d)[0] for d in (0.0, 0.25)] == [3.0, 3.0]
        and _cl_element(0.0, 0.75)[0] == 0.75
        and all(_cl_valve._thermal_model.draw_with_element_kw(_cl_valve._current_state, kw, 0.0) == kw for kw in (1.37, 2.41, 4.83))
        and all(_cl_derated.draw_with_element_kw(_cl_valve._current_state, kw, 0.0) == kw for kw in np.arange(1.03, 5.9, 0.17)))

_cl_hours = []

for _cl_gap in (0.01, _cl_eh.ExternalHeatConfig().min_sample_hours, 0.5, _cl_eh.ExternalHeatConfig().max_sample_hours, 30.0):
    _cl_det = _cl_eh.ExternalHeatDetector(_cl_eh.ExternalHeatConfig(enabled=True))
    for _cl_i, _cl_b in enumerate((40.0, 42.0)):
        _cl_seen = _cl_det.update(_cl_eh.ExternalHeatObservation(now=_CL_T0 + _cl_i * timedelta(hours=_cl_gap), buffer_temp=_cl_b))
    _cl_hours.append(_cl_seen.buffer_rise_c_per_h and round(_cl_seen.buffer_rise_c_per_h * _cl_gap, 6))

R.check("a tank's rise is read over a sample gap from the shortest to the longest allowed, both included, and over no other",
        _cl_hours == [None, 2.0, 2.0, 2.0, None], f"{_cl_hours}")

_cl_heats, _cl_told = [], _cl_house(mixing_valve_mode="smart_read")

with mock.patch.object(_pl_coord, "pump_heat_now_kw", lambda *at: _cl_heats.append(at[4:])), mock.patch.object(
        _cl_told, "_external_heat_override", lambda _reader: None):
    _cl_told._update_external_heat_detection(_cl_reader)

with mock.patch.object(LEARNERS_CODE, "pump_heat_now_kw", lambda *at: _cl_heats.append(at[4:])):
    learners_of(_cl_told).flow_bias.last_supply_c = 38.0
    learners_of(_cl_told).fold_flow_lift((3.0, 0.0))

R.check("the stove detector and the coupling learner ask the pump's heat at the buffer's own water", _cl_heats == [(47.5,), (55.0,)], f"{_cl_heats}")

_cl_off = ThermalModel(replace(_cl_valve._thermal_params, charge_offset_space_k=6.0))

R.check("the pump's heat now, into a buffer, is the step's own: at the outlet that charges it, not at the tank alone",
        _cl_now(_cl_off, None, 7.0, 3.0, 50.0) == _cl_heat(_cl_off.params, _cl_off.compute_cop(7.0, flow_temp=56.0), 3.0)
        < _cl_now(_cl_off, None, 7.0, 3.0))

sys.exit(R.close("FEATURE CHECKS (MODEL SEAM)"))
