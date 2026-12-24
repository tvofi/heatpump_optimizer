"""D4-k2-B1 harness: range-refusal error texts that state no bound (criterion F3).

Measures: over every (error key x flow x catalogue) cell where the key is one a
production numeric-range validator returns, the cells whose text -- after the
placeholders the flow actually passes are substituted -- contains neither a
digit nor any {placeholder}; i.e. the error says "out of range" without saying
what the range is.

Count's key: the error KEY the production seam delivers (driven, not read from
source), looked up in the catalogue the frontend reads for that flow
(``<flow>.error.<key>`` in strings.json and translations/*.json). A fix that
adds a bound to the text, or a placeholder the flow fills, moves the count.

Instrumented symbols:
  custom_components.heatpump_optimizer.config_flow:_StoredValuesAlwaysFit.async_show_form
      (a stored value outside a NumberSelector's bounds -> widened selector +
       error key on that field)
  custom_components.heatpump_optimizer.scenario_offer:_finite_field
      (a non-finite / below-minimum scenario number -> error key)

Run (from the repository root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D4-k2/B/f3_range_bounds.py
  ... --list      prints the universe, one cell per line (the enumerator)

Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674:
  RESULT range_cells=28 cells, RESULT range_cells_no_bound=28 cells (+-0)
Machine: shared Linux sandbox (counts only; contention-immune).
"""
import os

for _threads in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_threads, "1")

import json
import math
import pathlib
import re
import sys
import time

sys.path.insert(0, ".")
_t0_cpu, _t0_wall = time.process_time(), time.perf_counter()

import voluptuous as vol  # noqa: E402
from homeassistant.helpers import selector  # noqa: E402

from custom_components.heatpump_optimizer import config_flow as cf  # noqa: E402
from custom_components.heatpump_optimizer import const as c  # noqa: E402
from custom_components.heatpump_optimizer import scenario_offer as so  # noqa: E402

PKG = pathlib.Path("custom_components/heatpump_optimizer")
CATALOGUES = {"strings.json": PKG / "strings.json",
              **{f"{l}.json": PKG / "translations" / f"{l}.json"
                 for l in ("da", "de", "en", "fi", "nb", "sv")}}
FLOWS = ("config", "options")


class _Parent:
    def async_show_form(self, **kw):
        return kw


class _Probe(cf._StoredValuesAlwaysFit, _Parent):
    pass


def _stored_value_seam():
    """Drive the mixin with a stored 500 in a 0..100 field: key + placeholders."""
    schema = vol.Schema({
        vol.Optional("probe_field", description={"suggested_value": 500.0}):
            selector.NumberSelector(selector.NumberSelectorConfig(min=0, max=100, step=1)),
    })
    _p = _Probe(); from harness import FakeHass as _FH; _p.hass = _FH()
    res = _p.async_show_form(step_id="probe", data_schema=schema, errors={})
    errs = res.get("errors") or {}
    return errs.get("probe_field"), dict(res.get("description_placeholders") or {}), (0, 100)


def _scenario_seam():
    """Drive _finite_field with NaN on the flat-price field (min_val=0)."""
    errors = {}
    so._finite_field(errors, {c.CONF_SCENARIO_FLAT_PRICE: math.nan},
                     c.CONF_SCENARIO_FLAT_PRICE, min_val=0.0)
    return errors.get(c.CONF_SCENARIO_FLAT_PRICE), {}, (0, None)


def main():
    seams = {"config_flow:_StoredValuesAlwaysFit.async_show_form": _stored_value_seam(),
             "scenario_offer:_finite_field": _scenario_seam()}
    cats = {n: json.loads(p.read_text(encoding="utf-8")) for n, p in CATALOGUES.items()}
    cells, fails = [], []
    for seam, (key, holders, _bounds) in seams.items():
        if key is None:
            print(f"RESULT seam_silent_{seam.split(':')[1]}=1 (the seam returned no key)")
            continue
        for flow in FLOWS:
            for cname, cat in cats.items():
                cell = f"{cname}:{flow}.error.{key}"
                cells.append(cell)
                text = ((cat.get(flow) or {}).get("error") or {}).get(key)
                if text is None:
                    fails.append((cell, "missing"))
                    continue
                rendered = text
                for h, v in holders.items():
                    rendered = rendered.replace("{" + h + "}", str(v))
                if not re.search(r"\d|\{\w+\}", rendered):
                    fails.append((cell, text))
    if "--list" in sys.argv:
        for cell in cells:
            print(cell)
        return
    for seam, (key, holders, bounds) in seams.items():
        print(f"seam {seam}: key={key!r} placeholders_passed={sorted(holders)} nominal_bounds={bounds}")
    for cell, text in fails:
        print(f"FAIL {cell} | {text[:110]}")
    per_lang = {}
    for cell, _ in fails:
        per_lang[cell.split(":")[0]] = per_lang.get(cell.split(":")[0], 0) + 1
    for name in CATALOGUES:
        print(f"RESULT range_cells_no_bound[{name}]={per_lang.get(name, 0)} cells")
    # Null control: a validator key whose text does state its range
    # (cop_law.ERROR_COP_RANGE, options flow) under the same rule must pass.
    from custom_components.heatpump_optimizer import cop_law
    ctl = cop_law.map_errors("-10 0\n35 99 99\n45 3 3", "cop_map").get("cop_map")
    ctl_fail = sum(1 for cat in cats.values()
                   if not re.search(r"\d|\{\w+\}", (cat["options"]["error"].get(ctl) or "")))
    print(f"RESULT null_control_key={ctl}")
    print(f"RESULT null_control_no_bound={ctl_fail} cells (of {len(cats)}; must be 0)")
    print(f"RESULT range_keys={len({k for k, _, _ in seams.values() if k})} keys")
    print(f"RESULT range_cells={len(cells)} cells")
    print(f"RESULT range_cells_no_bound={len(fails)} cells")
    cpu, wall = time.process_time() - _t0_cpu, time.perf_counter() - _t0_wall
    print(f"RESULT thread_factor={cpu / wall if wall else 0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        swap = next(int(l.split()[1]) for l in open("/proc/vmstat") if l.startswith("pswpin "))
    except (OSError, StopIteration):
        swap = -1
    print(f"RESULT swapins={swap}")


if __name__ == "__main__":
    main()
