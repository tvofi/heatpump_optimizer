"""Round 11 class sweep, N-step-grid: every seam of the package where a number
meets a step grid. Such a seam is a declared selector/input (its max or its default/value off
min + k*step) or a number written to an entity (not quantised to the entity's
step).

Surfaces enumerated (the whole package, not only the judged sites):
  A  config_flow._OPTION_FIELDS / _questionnaire_fields number widgets, and
     config_flow._widen_to_fit applied to every slider (via the finder's
     step_grid.py, which hooks the delivered configs)
  B  services.yaml number selectors (step_grid.py)
  C  every <input type=number|range> in www/heatpump-optimizer-card.js, its
     value bound to a stored setting whose backend validator admits any float
     in range: probed in Chromium with that legal value (validity.stepMismatch
     or a value the range input sanitises away)
  D  every hass.services.async_call, and every call of the write door, in the package (AST): a numeric write
     (set_value / set_temperature / SETPOINT_SERVICES) whose data does not flow
     from a step-snapping call (_on_step, quantise_setpoint_c) is a seam

Command: PYTHONPATH=tests/hastub python3 <this> [--tree DIR] [--perturb|--perturb-write|--perturb-freq|--perturb-dup|--null] [--no-card]
  --no-card        surfaces A, B and D only: surface C needs node with playwright and Chromium, which
                   the test gate has none of, so the class ratchet runs this form
  --perturb        one planted numeric set_value with no step-snapping call appended to coordinator.py
                   in memory: write seams +1
  --perturb-dup    two same-named methods appended in memory, the first unsnapped: write seams +1
  --broken missing|exit  a tree without step_grid.py, or whose step_grid.py exits 3: must exit non-zero
  --controls      the class ratchet's null control and perturbation (ratchet.py)
  --perturb-write  inputs.write_setpoint's _on_step(...) replaced by float(value) in memory (one-line
                   re-introduction of the pre-#setpoint_step shape): write seams +1
  --perturb-freq   number_restore.command_frequency's write_setpoint replaced in memory by a raw call of the write
                   door (the pre-D16-s1-01 shape): write seams +1
  --null           run surfaces C and D on a clean fixture (a snapped write, an on-grid card input): 0
"""
import ast
import json
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from service_calls import door_names, sent  # noqa: E402

argv = sys.argv[1:]
TREE = argv[argv.index("--tree") + 1] if "--tree" in argv else os.getcwd()
PKG = os.path.join(TREE, "custom_components", "heatpump_optimizer")
HERE = os.path.dirname(os.path.abspath(__file__))
STEP_GRID = os.path.join(TREE, "dev/audit/rounds/round11/D14/s1/step_grid.py")
NULL = "--null" in argv
if "--broken" in argv:  # a tree whose step_grid.py is `missing`, or prints a clean result and exits 3 (`exit`)
    TREE = tempfile.mkdtemp(prefix="step-grid-broken-")
    PKG, STEP_GRID = os.path.join(TREE, "pkg"), os.path.join(TREE, "step_grid.py")
    os.makedirs(PKG)
    if argv[argv.index("--broken") + 1] == "exit":
        with open(STEP_GRID, "w", encoding="utf-8") as fh:
            fh.write("print('RESULT seams=0')\nraise SystemExit(3)\n")

SNAP = {"_on_step", "quantise_setpoint_c", "on_entity_grid"}
NUMERIC_SERVICES = {"set_value", "set_temperature"}


# ---------------------------------------------------------------- A + B
def selector_seams():
    if NULL:
        return []
    if not os.path.isfile(STEP_GRID):
        raise subprocess.CalledProcessError(2, [sys.executable, STEP_GRID, "--tree", TREE], "", f"missing {STEP_GRID}")
    env = dict(os.environ, PYTHONPATH=os.path.join(TREE, "tests", "hastub"))
    res = subprocess.run([sys.executable, STEP_GRID, "--tree", TREE], capture_output=True,
                         text=True, env=env, cwd=TREE)
    if res.returncode != 0:
        raise subprocess.CalledProcessError(res.returncode, res.args, res.stdout, res.stderr)
    out = res.stdout
    seams = {}
    for line in out.splitlines():
        if not line.startswith("SEAM "):
            continue
        tag = line[5:].split(":")[0]
        if tag == "widen":
            key = ("custom_components/heatpump_optimizer/config_flow.py", "_widen_to_fit")
        elif tag == "services":
            fld = line[5:].split(":")[1].strip()
            key = ("custom_components/heatpump_optimizer/services.yaml", fld)
        else:
            fld = line[5:].split(":")[2].strip()
            key = ("custom_components/heatpump_optimizer/config_flow.py", f"_OPTION_FIELDS.{fld}")
        seams.setdefault(key, []).append(line[5:])
    return [{"surface": "A/B", "file": k[0], "symbol": k[1], "evidence": v} for k, v in seams.items()]


# ---------------------------------------------------------------- C
# Each card input: the class it is found by, and the legal stored value its
# value binding can carry (the backend validator that admits it).
CARD_BINDINGS = {
    "wi-temp": (21.3, "comfort_temp_day: option_range = 16..26, any float"),
    "wi-dhw-min": (45.3, "dhw_min_temperature: option_range = 35..55, any float; max = published "
                   "dhw_min_temperature_max = round(dhw_setpoint - 5.0, 1), dhw_setpoint any float"),
    "wi-quiet-frac": (0.62, "silent_mode_power_fraction: apply_schedule option_range = 0.6..1.0, any float"),
    "sp-setpoint": (21.3, "manual_setpoint: assign_entity option_range = 0..30, any float"),
    "wi-wood-liters": (None, "liters only ever from this input's own value or the constant 50 (card :12869, :12880)"),
}
CARD_MAX_OVERRIDE = {"wi-dhw-min": 50.3}  # ceiling for a stored dhw_setpoint of 55.3

INPUT_RE = re.compile(r'<input\b([^>]*?)>', re.S)


def card_inputs(js):
    found = []
    for m in INPUT_RE.finditer(js):
        attrs = m.group(1)
        t = re.search(r'type="(number|range)"', attrs)
        if not t:
            continue
        cls = re.search(r'class="([^"]*)"', attrs)
        cls = cls.group(1).split()[-1] if cls else "?"
        get = lambda a: (re.search(a + r'="([^"]*)"', attrs) or [None, None])[1]
        line = js.count("\n", 0, m.start()) + 1
        found.append({"cls": cls, "type": t.group(1), "min": get("min"), "max": get("max"),
                      "step": get("step"), "line": line})
    return found


def probe_card(inputs):
    """Render each input in Chromium with its legal stored value; seam when the
    value is step-mismatched (number) or sanitised to another value (range)."""
    cases = []
    for i in inputs:
        val, why = CARD_BINDINGS.get(i["cls"], (None, "unbound"))
        if val is None:
            continue
        mn = i["min"] if i["min"] and "$" not in i["min"] else "35"
        mx = str(CARD_MAX_OVERRIDE.get(i["cls"], i["max"]))
        cases.append({**i, "minv": mn, "maxv": mx, "value": val, "why": why})
    if NULL:  # clean fixture: on-grid values
        cases = [{"cls": "null-range", "type": "range", "minv": "16", "maxv": "24", "step": "0.5", "value": 21.5,
                  "line": 0, "why": "null"},
                 {"cls": "null-number", "type": "number", "minv": "0", "maxv": "30", "step": "0.5", "value": 21.5,
                  "line": 0, "why": "null"}]
    js = r"""
const { chromium } = require('playwright');
(async () => {
  const cases = JSON.parse(process.argv[1]);
  const b = await chromium.launch(); const p = await b.newPage();
  const out = [];
  for (const c of cases) {
    const r = await p.evaluate((c) => {
      const el = document.createElement('input');
      el.type = c.type; el.min = c.minv; el.max = c.maxv; el.step = c.step;
      el.setAttribute('value', String(c.value)); document.body.appendChild(el);
      const res = {value: el.value, stepMismatch: el.validity.stepMismatch,
                   maxOffGrid: false};
      // max reachable? set the value to max and read back
      el.value = c.maxv; res.atMax = el.value; el.remove(); return res;
    }, c);
    out.push({...c, ...r});
  }
  console.log(JSON.stringify(out)); await b.close();
})();
"""
    res = subprocess.run(["node", "-e", js, json.dumps(cases)], capture_output=True, text=True)
    if res.returncode:
        raise SystemExit("card probe failed: " + res.stderr[-400:])
    seams = []
    stored = {c["cls"]: c["value"] for c in cases}
    for r in json.loads(res.stdout):  # r["value"] is the page's (sanitised) value
        reasons = []
        if r["stepMismatch"]:
            reasons.append(f"value {stored[r['cls']]} stepMismatch on {r['minv']}+k*{r['step']}")
        if r["type"] == "range" and abs(float(r["value"]) - float(stored[r["cls"]])) > 1e-9:
            reasons.append(f"range sanitises stored {stored[r['cls']]} to {r['value']}")
        if abs(float(r["atMax"]) - float(r["maxv"])) > 1e-9:
            reasons.append(f"max {r['maxv']} unreachable (reads {r['atMax']})")
        if reasons:
            seams.append({"surface": "C", "file": "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js",
                          "symbol": f"input.{r['cls']}", "line": r["line"],
                          "evidence": reasons, "binding": r["why"]})
    return seams


# ---------------------------------------------------------------- D
def _names(node):
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}


def _calls(node):
    out = set()
    for n in ast.walk(node):
        if isinstance(n, ast.Call):
            f = n.func
            out.add(f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else "")
    return out


def write_seams(sources):
    seams, sites = [], []
    for rel, src in sources.items():
        tree = ast.parse(src)
        door = door_names(tree)
        every = [f for f in ast.walk(tree) if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef))]
        funcs = {}  # name -> every function of that name: two classes of one file may share a method name
        for f in every:
            funcs.setdefault(f.name, []).append(f)
        for fn in every:
            tainted = set()
            for st in ast.walk(fn):
                if isinstance(st, ast.Assign) and (_calls(st.value) & SNAP or _names(st.value) & tainted):
                    for t in st.targets:
                        tainted |= _names(t)
            # Propagate taint from a snapped argument to sibling lambda parameters.
            lambda_tainted = {}
            for call in ast.walk(fn):
                if isinstance(call, ast.Call):
                    has_snapped_arg = any(
                        (_names(a) & tainted or _calls(a) & SNAP)
                        for a in call.args if not isinstance(a, ast.Lambda)
                    )
                    if has_snapped_arg:
                        for a in call.args:
                            if isinstance(a, ast.Lambda):
                                params = {p.arg for p in a.args.posonlyargs + a.args.args + a.args.kwonlyargs}
                                for inner in ast.walk(a.body):
                                    lambda_tainted.setdefault(id(inner), set()).update(params)
            for n in ast.walk(fn):
                args = sent(n, door)
                if args is None:
                    continue
                consts = {c.value for c in ast.walk(n) if isinstance(c, ast.Constant) and isinstance(c.value, str)}
                callee_consts = set()
                for name in _names(n) | _calls(fn):
                    if name in funcs and name != fn.name:
                        callee_consts |= {c.value for f in funcs[name] for c in ast.walk(f)
                                          if isinstance(c, ast.Constant) and isinstance(c.value, str)}
                svc_names = _names(n)
                numeric = bool(consts & NUMERIC_SERVICES or (callee_consts & NUMERIC_SERVICES and "service" in svc_names)
                               or "SETPOINT_SERVICES" in {x for x in _names(fn)})
                if consts & {"mqtt"} or not numeric:
                    sites.append((rel, fn.name, n.lineno, "non-numeric"))
                    continue
                data_names = set()
                for a in args[2:3] + [k.value for k in n.keywords if k.arg != "blocking"]:
                    data_names |= _names(a)
                snapped = bool(data_names & (tainted | lambda_tainted.get(id(n), set()))) or bool(_calls(n) & SNAP)
                sites.append((rel, fn.name, n.lineno, "snapped" if snapped else "UNSNAPPED"))
                if not snapped:
                    seams.append({"surface": "D", "file": rel, "symbol": fn.name, "line": n.lineno,
                                  "evidence": [f"numeric async_call at :{n.lineno} with data not flowing from "
                                               f"{'/'.join(sorted(SNAP))}"]})
    return seams, sites


def package_sources():
    if NULL:
        return {"fixture.py": (
            "async def write(hass, eid, value):\n"
            "    sent = _on_step(float(value), setpoint_step(hass, eid), 'nearest')\n"
            "    await hass.services.async_call('number', 'set_value', {'entity_id': eid, 'value': sent})\n"
            "async def off(hass, eid):\n"
            "    await hass.services.async_call('switch', 'turn_off', {'entity_id': eid})\n")}
    srcs = {}
    for f in sorted(os.listdir(PKG)):
        if f.endswith(".py"):
            srcs[f"custom_components/heatpump_optimizer/{f}"] = open(os.path.join(PKG, f), encoding="utf-8").read()
    if "--perturb" in argv:
        # One planted instance: a numeric set_value whose data does not flow from _on_step.
        srcs["custom_components/heatpump_optimizer/coordinator.py"] += (
            "\n\nasync def _planted_off_grid(hass, eid, value):\n"
            "    await hass.services.async_call('number', 'set_value', {'entity_id': eid, 'value': value})\n")
    if "--perturb-dup" in argv:
        # One planted instance in the first of two same-named methods; the second is snapped.
        srcs["custom_components/heatpump_optimizer/coordinator.py"] += (
            "\n\nclass _PlantedA:\n    async def _planted_push(self, hass, eid, value):\n"
            "        await hass.services.async_call('number', 'set_value', {'entity_id': eid, 'value': value})\n"
            "\n\nclass _PlantedB:\n    async def _planted_push(self, hass, eid, value):\n"
            "        sent = _on_step(value, 1.0, 'nearest')\n"
            "        await hass.services.async_call('number', 'set_value', {'entity_id': eid, 'value': sent})\n")
    if "--perturb-write" in argv:
        k = "custom_components/heatpump_optimizer/inputs.py"
        old = "on_entity_grid(hass, entity_id, value)"
        assert old in srcs[k]
        srcs[k] = srcs[k].replace(old, "float(value)")
    if "--perturb-freq" in argv:
        k = "custom_components/heatpump_optimizer/number_restore.py"
        old = "lambda value: write_setpoint(hass, entity_id, value)"
        assert old in srcs[k]
        srcs[k] = srcs[k].replace(old, "lambda value: write_door.call(hass, 'number', 'set_value', {'entity_id': entity_id, 'value': value})")
    return srcs


def main():
    sel = selector_seams()
    card = []
    if "--no-card" not in argv:
        js = "" if NULL else open(os.path.join(PKG, "www", "heatpump-optimizer-card.js"), encoding="utf-8").read()
        card = probe_card(card_inputs(js))
    writes, sites = write_seams(package_sources())
    for s in sel + card + writes:
        print("SEAM", s["file"], s["symbol"], "|", "; ".join(s["evidence"])[:300])
    for rel, fn, ln, kind in sites:
        print("SITE", f"{rel}:{ln}", fn, kind)
    print(f"RESULT seams_selectors={len(sel)} sites")
    print(f"RESULT seams_card={len(card)} inputs")
    print(f"RESULT seams_writes={len(writes)} call sites")
    print(f"RESULT write_sites={len(sites)} async_call sites")
    print(f"RESULT seams_total={len(sel) + len(card) + len(writes)}")
    if "--json" in argv:
        json.dump(sel + card + writes, open(argv[argv.index("--json") + 1], "w"), indent=1)


if __name__ == "__main__":
    if "--controls" in argv:  # the class's null control and perturbation (ratchet.py)
        sys.path.insert(0, HERE)
        import ratchet
        sys.exit(ratchet.main(["--controls", "N-step-grid"]))
    main()
