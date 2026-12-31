"""Review harness (the reviewer's own). Run from the head's tree:
    PYTHONPATH=tests python3 review_harness.py <base harness_headers.py>
RESULT lines: old/new verdicts per logged run at growth 1, 1.25, 1.5, 2; probe attacks; run_harness end to end on a real spinning child."""
import importlib.util, io, contextlib, os, sys, tempfile
from pathlib import Path
sys.path.insert(0, "tests")
def load(name, path):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
new, old = load("hh_new", "tests/harness_headers.py"), load("hh_old", sys.argv[1])
# job log lines `cpu`, `host_probe:` and `sysid_estimator_frontier.py: cpu=`, read by the reviewer (first attempts unless said)
RUNS = [("52949111142","9V45",21.679,127.8),("52957790049","6973P-C",25.125,155.2),("52900488582","6975P-C",26.153,159.6),
 ("52940660780","9V74",29.576,204.0),("52924545343","8573C",36.748,213.2),("52900190657","8573C",37.121,212.9),
 ("52930275652","8573C",37.227,216.6),("52964032212/1","9V74",38.243,265.7),("52956819839","9V74",39.015,262.5),
 ("52912209828","7763",41.077,352.1),("52973856367/1","7763",41.025,343.4),("52971666786/1","7763",41.295,350.8),
 ("52971666786/2 job 164051108675","7763",40.899,357.5)]
B = 480
def verdicts(probe, cpu):
    env = {"HPO_PROBE_S": str(probe)}
    f = lambda ok, c: "killed" if c > B else ("pass" if ok else "red")
    return f(old.headroom_verdict(cpu, B, env)[1], cpu), f(new.headroom_verdict(cpu, B, env, "3.14")[1], cpu)
print("run | host | probe | cpu | new limit | refused from old/new | then old/new at 1, 1.25, 1.5, 2")
tally = {}
for run, host, p, c in RUNS:
    lim = new.headroom_s(B, {"HPO_PROBE_S": str(p)}, "3.14"); cells = []
    for g in (1, 1.25, 1.5, 2):
        o, n = verdicts(p, c * g); cells.append(f"{o}/{n}")
        t = tally.setdefault(g, [0, 0]); t[0] += o != "pass"; t[1] += n != "pass"
        assert not (o == "pass" and n != "pass"), "new stricter than old"
    print(run, host, p, c, f"{lim:.0f}", f"{240/c:.2f}/{lim/c:.2f}", *cells, sep=" | ")
for g, (o, n) in tally.items(): print(f"RESULT growth_{g}_not_passing old={o} new={n} of={len(RUNS)}")
print("-- probe attacks: limit in s for the 480 s bound (240 = nothing widened, 456 = cap)")
for raw in (None, "", " ", "0", "-0.0", "-5", "nan", "inf", "-inf", "1e999", "1e-9", "fast", "41,3", "0x29", "4_1", "22.4", "41.3", "42.56", "55.9", "56.0", "56.1", "1000"):
    env = {} if raw is None else {"HPO_PROBE_S": raw}
    print(f"RESULT probe[{raw!r}] limit={new.headroom_s(B, env, '3.14'):.1f} on_unknown_python={new.headroom_s(B, env, '3.99'):.1f}")
print("-- run_harness end to end: a child that really burns CPU, bound 6 s, so the reference limit is 3 s")
with tempfile.TemporaryDirectory() as d:
    for burn in (2.0, 4.0, 5.85):
        f = Path(d) / f"burn{burn}.py"
        f.write_text(f"import time\nwhile time.process_time() < {burn}: pass\nprint('RESULT x=1')\n")
        for probe in (None, "21.7", "41.3", "1000"):
            os.environ.pop("HPO_PROBE_S", None)
            if probe: os.environ["HPO_PROBE_S"] = probe
            for tag, m in (("old", old), ("new", new)):
                got = []
                m.R = type("R", (), {"check": staticmethod(lambda l, ok, d="": got.append((l, ok)))})
                m.CPU_LIMIT_OVERRIDES_S[str(f)] = 6
                with contextlib.redirect_stdout(io.StringIO()): m.run_harness(str(f))
                print(f"RESULT burn={burn} probe={probe} {tag} exits0={got[0][1]} headroom={'pass' if got[1][1] else 'red'}")
