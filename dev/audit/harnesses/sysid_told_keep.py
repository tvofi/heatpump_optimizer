"""The keep table for the sysid adoption gate's priced terms (#3767; R11-SEAM-learners).

Design/R11-SEAM-learners section 3.3 (revision 3) prices each candidate term of
the #1410 adoption interval against liveness. The test is the 8 noise-free nights of
``tests/features.py``'s R9-P5 liveness check (``_r9p5_derived_night``: the
derived single-zone presets of four structures, pre-1960 and 1960-80, plant
equal to its declaration). Of those, that check requires at least 6 to adopt.
This patches only symbols the tree has, one arm at a time:

- ``base``: the tree as shipped;
- ``noise_off``: ``READING_NOISE_WEIGHT`` 0, the gate without the reading-noise
  attenuation (D2-s3-10). Its null: it equals an untouched tree before the term
  night by night (the four components below, to four decimals);
- ``width<kw>``: the intercept prior's width ``SLAB_INTERCEPT_PRIOR_SD_KW`` at
  0.10, 0.12, 0.15 and 0.3 kW (D7-s2-02's candidate unlearned width; not built).

The told COP and outdoor widths and the residual's autocorrelation factor have
no symbol in the tree (not built, section 3.3): their tables are the note's
snapshot, re-taken only by porting 5ec5f3d9f0's members onto a scratch copy.

    PYTHONPATH=tests/hastub:tests python3 dev/audit/harnesses/sysid_told_keep.py

Rows: ``RESULT keep_<arm>=<adopted>/8`` and, per night, ``NIGHT <arm> <structure>
<era> profile= prior= told= noise= hw= bar= adopts=``. A tree without
``READING_NOISE_WEIGHT`` (a base before the term) runs the ``base`` and width
arms and prints ``noise=-``.
"""
from __future__ import annotations

import os
import sys
from datetime import datetime, timedelta, timezone

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path[:0] = ["tests", "custom_components"]

import numpy as np  # noqa: E402

import harness  # noqa: E402,F401
from profiles import house  # noqa: E402
from heatpump_optimizer import presets  # noqa: E402
from heatpump_optimizer import sysid as S  # noqa: E402
from heatpump_optimizer.sysid import HousePlant  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402

NIGHT = datetime(2026, 1, 15, 23, 0, tzinfo=timezone.utc)
STRUCTURES = (presets.STRUCTURE_TIMBER_CRAWLSPACE, presets.STRUCTURE_TIMBER_SLAB,
              presets.STRUCTURE_CONCRETE_SLAB, presets.STRUCTURE_MASONRY)
ERAS = (presets.ERA_PRE_1960, presets.ERA_1960_1980)
WIDTHS_KW = (0.10, 0.12, 0.15, 0.3)


def night(structure: str, era: str, arm: str) -> bool:
    """Whether the gate admits this derived preset's noise-free night; prints its components."""
    cfg = house(two_zone=False, dhw=False)
    derived = presets.derive(presets.BuildingPreset(
        structure=structure, era=era, heated_area_m2=120, lower_emitter=presets.EMITTER_FLOOR))
    derived.pop("heating_response_hours", None)
    cfg.update(derived)
    decl = ThermalParameters.from_config(cfg)
    decl.two_zone_enabled = False
    model = ThermalModel(ThermalParameters.from_config(cfg))
    model.params.two_zone_enabled = False
    ua = float(decl.heat_loss_coefficient * decl.house_heat_loss_scale)
    sid = S.SystemIdentification(S.SysIdConfig(min_days_between_runs=0.0, gains_prior_kw=float(decl.internal_gains)))
    if not sid.arm(NIGHT, plant=decl):
        return False
    hold = max(ua * 21.0 - float(decl.internal_gains), 0.0)
    st = ThermalState(room_temperature=21.0,
                      slab_temperature=21.0 + hold / max(float(decl.slab_heat_transfer), 1e-9),
                      outdoor_temperature=0.0)
    when = NIGHT
    for _ in range(32):
        override = sid.step(
            now=when, room_temp=st.room_temperature, outdoor_temp=0.0, price=0.1,
            price_horizon=np.full(48, 1.0), learner_samples=0, max_power_kw=3.5, cop=3.0,
            plan_power_kw=hold / 3.0,
            house=HousePlant(ua=ua, capacity=float(decl.room_thermal_mass), gains=float(decl.internal_gains),
                             slab_mass=float(decl.slab_thermal_mass), slab_transfer=float(decl.slab_heat_transfer)),
        )
        if not sid.active:
            break
        el = hold / 3.0 if override is None else float(override)
        for _ in range(15):
            st = model.simulate_step(st, electrical_power=0.0, outdoor_temp=0.0, dt_hours=1.0 / 60,
                                     external_heat_kw=el * 3.0)
        when += timedelta(hours=0.25)
    res = sid.result
    admit = bool(S.adoption_decision(res, decl).admit)
    noise = getattr(res, "ua_noise_halfwidth", None)
    hw = S.slab_ua_adoption_halfwidth(res.ua_profile_halfwidth, res.ua_prior_halfwidth, res.ua_told_halfwidth,
                                      *([noise] if hasattr(res, "ua_noise_halfwidth") else []))

    def f(v: float | None) -> str:
        return "-" if v is None else f"{v:.4f}"

    print(f"NIGHT {arm} {structure} {era} profile={f(res.ua_profile_halfwidth)} prior={f(res.ua_prior_halfwidth)} "
          f"told={f(res.ua_told_halfwidth)} noise={f(noise)} hw={f(hw)} bar={S.UA_ADOPTION_HALFWIDTH_BAR:.4f} "
          f"adopts={admit}", flush=True)
    return admit


def kept(arm: str, **patch: float) -> None:
    saved = {k: getattr(S, k) for k in patch}
    for k, v in patch.items():
        setattr(S, k, v)
    try:
        got = sum(night(s, e, arm) for s in STRUCTURES for e in ERAS)
    finally:
        for k, v in saved.items():
            setattr(S, k, v)
    print(f"RESULT keep_{arm}={got}/{len(STRUCTURES) * len(ERAS)}", flush=True)


def main() -> None:
    kept("base")
    if hasattr(S, "READING_NOISE_WEIGHT"):
        kept("noise_off", READING_NOISE_WEIGHT=0.0)
    for w in WIDTHS_KW:
        kept(f"width{w:g}", SLAB_INTERCEPT_PRIOR_SD_KW=w)


if __name__ == "__main__":
    main()
