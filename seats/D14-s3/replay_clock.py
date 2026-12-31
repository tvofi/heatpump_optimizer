"""D14-s3 M3/M4 (nightly replay as instrument): readers whose clock the replay does not freeze.
Metric: InputReader._age_gate calls in a replayed window judged at a clock >1 h from the frozen cycle clock (off_clock), and of these the readings marked stale that the frozen clock calls fresh (false_stale).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_clock.py
published_diff: published series that differ between the two clocks on the same recorded window.
Hooks: heatpump_optimizer.inputs:InputReader._age_gate through tests/replay.py:run_fixture.
Arms fault_*: the recorded fault input is `on` throughout; fault_held = fault_hold.holding calls answering true.
Perturbation (arm `frozen`): inputs.datetime.now answers the frozen instant -> off_clock and false_stale go to 0.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64; counts only, exact (off_clock independent of the run date)."""
import os
for v in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "VECLIB_MAXIMUM"): os.environ.setdefault(v + "_NUM_THREADS" if v != "VECLIB_MAXIMUM" else v + "_THREADS", "1")
import sys, json, pathlib, subprocess, tempfile, collections, time
H = pathlib.Path(__file__).resolve().parent; R = H.parents[5]
def fault_on(fix):
    """The recorded fault entity reads `on` from the window's start, reported at every row."""
    a = fix["window"]["start"]; fix["states"]["binary_sensor.heat_pump_fault"] = [[a, "on", {"device_class": "problem"}, fix["window"]["end"]]]
    return fix
def child(fx, arm):
    sys.path[:0] = [str(R / "tests"), str(R / "custom_components"), str(R), str(H)]; os.chdir(R)
    import stress, replay, replay_variants as rv  # noqa: F401
    rv.quiet()
    import datetime as dtm
    from homeassistant.util import dt as du
    from heatpump_optimizer import inputs
    if arm.endswith("frozen"):
        class M(type):
            def __instancecheck__(cls, x): return isinstance(x, dtm.datetime)  # the reader's own type checks hold
        class D(dtm.datetime, metaclass=M):
            @classmethod
            def now(cls, tz=None): return du.utcnow().astimezone(tz) if tz else du.utcnow()
        inputs.datetime = D
    C = collections.Counter(); keys = collections.Counter(); sites = collections.Counter(); real = inputs.InputReader._age_gate
    def gate(self, reading, state):
        real(self, reading, state); C["calls"] += 1
        if du._FROZEN is None: return
        if abs((self._utcnow() - du.utcnow()).total_seconds()) > 3600:
            C["off_clock"] += 1
            f = sys._getframe(1)
            while f and (f.f_code.co_filename.endswith("inputs.py")): f = f.f_back
            sites[f"{pathlib.Path(f.f_code.co_filename).name}:{f.f_code.co_name}"] += 1
            age = inputs.state_age(state, du.utcnow()); lim = reading.max_age_minutes
            a = age.total_seconds() / 60 if hasattr(age, "total_seconds") else age
            if reading.problem == "stale" and lim is not None and a is not None and 0 <= a <= lim: C["false_stale"] += 1; keys[reading.key] += 1
    inputs.InputReader._age_gate = gate
    fix = rv.trim(json.loads((R / "tests/replay" / f"{rv.FX[fx]}.json").read_text()), fx)
    held = []
    if arm.startswith("fault"):
        fix = fault_on(fix)
        from heatpump_optimizer import fault_hold
        rh = fault_hold.holding
        def holding(*a, **k): r = rh(*a, **k); held.append(bool(r)); return r
        fault_hold.holding = holding
    rec = []; rs = replay.sweep
    def sweep(e, a, er, t):
        r = rs(e, a, er, t); rec.append((t.isoformat(), {x["entity_id"]: (x["available"], x["state"], x["unit"], x["attributes"]) for x in r})); return r
    replay.sweep = sweep
    p = pathlib.Path(tempfile.mkdtemp()) / f"{rv.FX[fx]}.json"; p.write_text(json.dumps(fix)); res = replay.run_fixture(p, None)
    (pathlib.Path(os.environ["RC_OUT"]) / f"{fx}_{arm}.json").write_text(json.dumps(dict(rec=rec), default=str))
    off = sum(res["counts"][k] for k in res["counts"] if k != "cycle_cost")
    print(f"RESULT {fx}_{arm}_calls={C['calls']} gates"); print(f"RESULT {fx}_{arm}_off_clock={C['off_clock']} gates", dict(sites))
    print(f"RESULT {fx}_{arm}_false_stale={C['false_stale']} readings", dict(keys)); print(f"RESULT {fx}_{arm}_replay_offenders={off} rows")
    if held: print(f"RESULT {fx}_{arm}_fault_held={sum(held)} of {len(held)} calls")
    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}")
if __name__ == "__main__":
    if sys.argv[1:2] == ["--child"]: child(*sys.argv[2:4]); sys.exit()
    os.environ["RC_OUT"] = tempfile.mkdtemp()
    ps = [subprocess.Popen([sys.executable, __file__, "--child", f, a], env=dict(os.environ, PYTHONPATH=str(R / "tests/hastub"), HASTUB_TZ="Europe/Stockholm")) for f, a in [("ins", "asis"), ("ins", "frozen"), ("ins", "fault_asis"), ("ins", "fault_frozen")]]
    for p in ps: p.wait()
    sys.path.insert(0, str(H)); import replay_variants as rv
    J = lambda n: json.loads((pathlib.Path(os.environ["RC_OUT"]) / n).read_text())
    for a in ("", "fault_"):
        df = rv.diff(J(f"ins_{a}frozen.json"), J(f"ins_{a}asis.json"))
        print(f"RESULT ins_{a or 'base_'}published_diff_asis_vs_frozen={len(df)} series", [x.replace("heat_pump_optimizer_", "") for x in df][:40])
    print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
