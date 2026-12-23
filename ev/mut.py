# reviewer's mutant driver: one mutant per run, each in its own detached worktree at the head
import subprocess, sys, time, os, queue, threading
from pathlib import Path
H = Path.home(); P = "custom_components/heatpump_optimizer/"
M = [  # id, file, old, new, test
 ("null-inert", "duty_ledger.py", "VERDICT_ALIASES: dict[str, str] = {", "VERDICT_ALIASES: dict[str, str] = { ", "block_duty"),
 ("dl-verdict-revert", "duty_ledger.py", 'not rose else "unmeasured"', 'not rose else "unknown"', "block_duty"),
 ("dl-alias-dropped", "duty_ledger.py", "VERDICT_ALIASES.get(verdict, verdict)", "verdict", "block_duty"),
 ("dl-guard1-off", "duty_ledger.py", 'if not isinstance(raw, dict) or raw.get("verdict") not in STORED_VERDICTS or f"{path}/start" in bounded:', "if False:", "block_duty"),
 ("dl-guard1-verdict-term", "duty_ledger.py", 'raw.get("verdict") not in STORED_VERDICTS or ', "", "block_duty"),
 ("dl-guard1-bounded-term", "duty_ledger.py", ' or f"{path}/start" in bounded:', ":", "block_duty"),
 ("dl-guard2-off", "duty_ledger.py", "if start is None or start != plan_step_start(start):", "if False:", "block_duty"),
 ("dl-guard2-boolop", "duty_ledger.py", "if start is None or start != plan_step_start(start):", "if start is None and start != plan_step_start(start):", "block_duty"),
 ("dl-guard2-grid-term", "duty_ledger.py", "if start is None or start != plan_step_start(start):", "if start is None:", "block_duty"),
 ("store-choices-revert", "store.py", 'Domain("choice", choices=STORED_VERDICTS)', 'Domain("choice", choices=STORED_VERDICTS[:-1])', "block_duty"),
 ("null-inert-ent", "button.py", "return debugger.collector_for(self.coordinator) is not None", "return (debugger.collector_for(self.coordinator) is not None)", "entities"),
 ("mode-fallback", "sensor.py", '(_as_str(self.coordinator.data.get("mode")) or None)', '(_as_str(self.coordinator.data.get("mode")) or "unknown")', "entities"),
 ("action-fallback", "sensor.py", '.get("mode")) or None) if self.coordinator.data else None\n\n    @property\n    def extra', '.get("mode")) or "unknown") if self.coordinator.data else None\n\n    @property\n    def extra', "entities"),
 ("insight-none", "sensor.py", '                return "normal"\n        return None', '                return "normal"\n        return "normal"', "entities"),
 ("insight-old-token", "sensor.py", 'return "no_forecast"', 'return "no forecast"', "entities"),
 ("spread-class", "sensor.py", "    _attr_device_class = _TEMPERATURE_DELTA\n    _attr_state_class = SensorStateClass.MEASUREMENT\n    _attr_native_unit_of_measurement = \"K\"\n    _attr_suggested_display_precision = 1\n", "    _attr_state_class = SensorStateClass.MEASUREMENT\n    _attr_native_unit_of_measurement = \"K\"\n    _attr_suggested_display_precision = 1\n", "entities"),
 ("hybrid-map", "hybrid_source.py", "return STATE_AVAILABILITY_UNKNOWN if status == REASON_UNKNOWN else str(status)", "return str(status)", "entities"),
 ("finalize-default-true", "button.py", "return debugger.collector_for(self.coordinator) is not None", "return True", "entities"),
 ("finalize-default-false", "button.py", "return debugger.collector_for(self.coordinator) is not None", "return False", "entities"),
 ("device-name", "coordinator.py", 'name=self.entry.title or "Heat Pump Optimizer"', 'name="Heat Pump Optimizer"', "entities"),
 ("device-name-no-default", "coordinator.py", 'name=self.entry.title or "Heat Pump Optimizer"', 'name=self.entry.title', "entities"),
 ("icon-frozen", "icons.json", '"default": "mdi:check-circle-outline",\n        "state": {\n          "on": "mdi:alert-decagram-outline"\n        }', '"default": "mdi:check-circle-outline"', "entities"),
 ("dup-name-sv", "translations/sv.json", "Extra värmekälla: status", "Extra värmekälla", "entities"),
]
SCRIPT={"entities":"entities_slice"}
trees = queue.Queue()
for t in sys.argv[2:]: trees.put(H / t)
(H / "ev/m").mkdir(parents=True, exist_ok=True)
out = open(H / f"ev/m/RESULTS.{sys.argv[1]}{os.environ.get("ONLY","")}.txt", "w"); lock = threading.Lock()
WANT=sys.argv[1]; M=[m for m in M if m[4]==WANT and (not os.environ.get('ONLY') or m[0]==os.environ['ONLY'])]
def run(m):
    mid, f, old, new, test = m
    t = trees.get(); p = t / P / f; src = p.read_text()
    try:
        n = src.count(old)
        if n != 1: line = f"{mid}: BAD-ANCHOR count={n}"
        else:
            p.write_text(src.replace(old, new)); s = time.time()
            env = dict(os.environ, GOLDEN_MODE="drift", OMP_NUM_THREADS="1", PYTHONPATH="tests/hastub", PYTHONDONTWRITEBYTECODE="1")
            r = subprocess.run([sys.executable, f"tests/{SCRIPT.get(test,test)}.py"], cwd=t, env=env, capture_output=True, text=True)
            o = r.stdout + r.stderr; (H / f"ev/m/{mid}.log").write_text(o[-60000:])
            bad = [l.strip()[:200] for l in o.splitlines() if "FAIL" in l or l.startswith(("ValueError", "NameError", "TypeError", "AttributeError"))]
            fs={l.strip()[:150] for l in o.splitlines() if l.strip().startswith('FAIL')}
            if test=='entities':
                base={l.strip()[:150] for l in open(H/'ev/t/head.slice.log') if l.strip().startswith('FAIL')}; bad=sorted(fs-base); r.returncode=int(bool(bad))
            line = f"{mid} [{test}] {'SURVIVED' if r.returncode == 0 else 'KILLED'} rc={r.returncode} {time.time()-s:.0f}s :: " + " | ".join(bad[:3])
    finally:
        p.write_text(src); trees.put(t)
    with lock: out.write(line + "\n"); out.flush(); print(line, flush=True)
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(len(sys.argv)-2) as ex: list(ex.map(run, M))
print("MUTANTS DONE", flush=True)
