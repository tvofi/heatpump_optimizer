"""D14 detector, class N-step-grid: a number field's minimum, maximum or value is
not on its own step grid (base = min, as <input type=number|range> and ha-slider
read it), so native validity flags a legal value and a spinner click lands off-grid.

Command:  PYTHONPATH=tests/hastub python3 harnesses/N-step-grid/detect.py --repo .
Property: for every numeric field the package declares, every value the field can be
          handed lies on min + k*step: its max, its default/example, and -- for a card
          input that edits a stored option -- every value the option's own config-flow
          selector admits (backend grid must be a subset of the card grid).
Key:      the delivered selector config (config_flow._OPTION_FIELDS widgets as built by
          production, _widen_to_fit's output), services.yaml as loaded, and the card's
          <input> attributes as shipped; never a comment or a docstring.
Surfaces: (A) config_flow._OPTION_FIELDS NumberSelectors (+ _widen_to_fit with a stored
          value 0.3 below min); (B) services.yaml number selectors; (C) card
          <input type=number|range> with numeric step.
Count:    seams = numeric fields examined on the three surfaces; instances = seams off grid.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (expected seams=170 instances=1).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import re
import sys
import time

argv = sys.argv[1:]
REPO = os.path.abspath(argv[argv.index("--repo") + 1] if "--repo" in argv else os.getcwd())
PKG = os.path.join(REPO, "custom_components", "heatpump_optimizer")

# Card input class -> the stored option whose value the input is initialised from
# (read off the card source: currentComfortTemp -> comfort_temp_day, currentDhwMin ->
# dhw_min_temperature, silent_mode_power_fraction, slot.manual_setpoint ->
# mixing_valve_target via assign_entity).  None = no stored option behind it.
CARD_BACKEND = {
    "wi-temp": "comfort_temp_day",
    "wi-dhw-min": "dhw_min_temperature",
    "wi-quiet-frac": "silent_mode_power_fraction",
    "sp-setpoint": "mixing_valve_target",
    "wi-wood-liters": None,
}


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def on_grid(value, base, step):
    if step in (None, "any") or value is None or base is None:
        return True
    k = (float(value) - float(base)) / float(step)
    return abs(k - round(k)) < 1e-6


def check(cfg, default):
    step = cfg.get("step", 1)
    if step == "any":
        return []
    out = []
    lo, hi = cfg.get("min"), cfg.get("max")
    if hi is not None and not on_grid(hi, lo, step):
        out.append(f"max {hi} off {lo}+k*{step}")
    if isinstance(default, (int, float)) and not isinstance(default, bool) and not on_grid(default, lo, step):
        out.append(f"default {default} off {lo}+k*{step}")
    return out


def surface_a(seams, backend):
    if not os.path.exists(os.path.join(PKG, "config_flow.py")):
        return
    sys.path[:0] = [os.path.join(REPO, "tests", "hastub"), REPO]
    from custom_components.heatpump_optimizer import config_flow as cf
    from homeassistant.helpers import selector
    for f in cf._OPTION_FIELDS:
        w = f.widget
        if not isinstance(w, selector.NumberSelector):
            continue
        cfg = dict(w.config)
        backend[f.key] = cfg
        default = f.default if isinstance(f.default, (int, float)) else None
        bad = []
        if str(cfg.get("mode")) == "box" and cfg.get("step") != "any" and not on_grid(default, cfg.get("min"), cfg.get("step")):
            bad.append("box with pinned step, default off grid")
        bad += check(cfg, default)
        if cfg.get("step") != "any" and cfg.get("min") is not None and default is not None:
            wid = cf._widen_to_fit(w, [float(cfg["min"]) - 0.3])
            if wid is not None:
                bad += ["after widen: " + r for r in check(dict(wid.config), default) if r.startswith("default")]
        seams.append((f"config_flow.py:_OPTION_FIELDS[{f.key}]", bad))


def surface_b(seams):
    path = os.path.join(PKG, "services.yaml")
    if not os.path.exists(path):
        return
    import yaml
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    lines = text.splitlines()
    svcs = yaml.safe_load(text) or {}
    for sname, spec in svcs.items():
        for fname, field in ((spec or {}).get("fields") or {}).items():
            n = ((field or {}).get("selector") or {}).get("number")
            if n is None:
                continue
            cfg = {"step": n.get("step", 1), "min": n.get("min"), "max": n.get("max")}
            d = field.get("default", field.get("example"))
            ln = next((i + 1 for i, l in enumerate(lines) if re.match(rf"\s+{re.escape(fname)}:\s*$", l)), 0)
            seams.append((f"services.yaml:{ln}:{sname}.{fname}", check(cfg, d if isinstance(d, (int, float)) else None)))


def surface_c(seams, backend):
    www = os.path.join(PKG, "www")
    if not os.path.isdir(www):
        return
    for fn in sorted(os.listdir(www)):
        if not fn.endswith(".js"):
            continue
        src = open(os.path.join(www, fn), encoding="utf-8").read()
        consts = {m.group(1): m.group(2) for m in re.finditer(r"^const ([A-Z_][A-Z0-9_]*) = (-?[0-9.]+);", src, re.M)}

        def resolve(raw):
            if raw is None:
                return None
            m = re.fullmatch(r"\$\{([A-Z_][A-Z0-9_]*)\}", raw.strip())
            return num(consts.get(m.group(1))) if m else num(raw)

        for m in re.finditer(r"<input\b(.*?)>", src, re.S):
            body = m.group(1)
            typ = re.search(r'type="([a-z-]+)"', body)
            if not typ or typ.group(1) not in ("number", "range"):
                continue
            attrs = dict(re.findall(r'\b(min|max|step|value)="([^"]*)"', body))
            cls = re.search(r'class="([^"]*)"', body)
            name = [c for c in (cls.group(1).split() if cls else []) if c in CARD_BACKEND] or (cls.group(1).split()[-1:] if cls else ["?"])
            name = name[0]
            line = src.count("\n", 0, m.start()) + 1
            step = attrs.get("step", "1")
            step_v = "any" if step == "any" else num(step)
            lo, hi, val = resolve(attrs.get("min")), resolve(attrs.get("max")), resolve(attrs.get("value"))
            bad = check({"step": step_v, "min": lo if lo is not None else 0, "max": hi}, val)
            be = CARD_BACKEND.get(name)
            if be and be in backend and step_v not in (None, "any"):
                bc = backend[be]
                bstep = bc.get("step")
                if bstep == "any":
                    bad.append(f"stored option {be} is step 'any' ({bc.get('min')}..{bc.get('max')}); card grid {lo}+k*{step_v}")
                elif not on_grid(bstep, 0, step_v) or not on_grid(bc.get("min"), lo, step_v):
                    bad.append(f"stored option {be} grid {bc.get('min')}+k*{bstep} not on card grid {lo}+k*{step_v}")
            seams.append((f"www/{fn}:{line}:input.{name}", bad))


def main():
    t0 = time.process_time(); th0 = time.thread_time()
    seams, backend = [], {}
    surface_a(seams, backend)
    surface_b(seams)
    surface_c(seams, backend)
    inst = 0
    for where, bad in seams:
        if bad:
            inst += 1
            print(f"{where} instance: " + "; ".join(bad))
        else:
            print(f"{where} guarded")
    pc = time.process_time() - t0; tc = time.thread_time() - th0
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT seams={len(seams)} instances={inst}")


if __name__ == "__main__":
    main()
