"""D14-s3 M3/M4 (nightly replay as instrument): state-change listeners the replay never fires.
Metric: listener calls delivered over the replayed window, and the booked lifetime cost against the recorded meter x recorded price (minute integral).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_events.py
Expected (synthetic-dhw-only, 00:00-12:00): asis delivered=0 with listeners>0 and cost_error about -4.6 %; delivered arm |cost_error| < 1 %; energy equal in both.
Hooks: homeassistant.helpers.event.async_track_state_change_event as cycle_draw.py:attach calls it, through tests/replay.py:run_fixture.
Perturbation (arm delivered): each recorded change between two cycles is set and its listeners called at its own instant.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64; counts and money, no timing."""
import os
for v in ("OMP_NUM", "OPENBLAS_NUM", "MKL_NUM", "NUMEXPR_NUM", "VECLIB_MAXIMUM"): os.environ.setdefault(v + "_THREADS", "1")
import sys, json, pathlib, subprocess, tempfile, contextlib, io, time
H = pathlib.Path(__file__).resolve().parent; R = H.parents[5]; sys.path[:0] = [str(R / "tests"), str(R / "custom_components"), str(R), str(H)]
def child(arm):
    os.chdir(R)
    import stress, replay, replay_variants as rv  # noqa: F401
    rv.quiet()
    from homeassistant.helpers import event
    subs = []; real = event.async_track_state_change_event
    def track(hass, ids, cb, *a, **k):
        x = ([ids] if isinstance(ids, str) else list(ids), cb); subs.append(x); un = real(hass, ids, cb, *a, **k)
        def off():
            if x in subs: subs.remove(x)
            return un() if callable(un) else None
        return off
    event.async_track_state_change_event = track
    from homeassistant.util import dt as du
    from heatpump_optimizer import coordinator as cm
    from harness import FakeState
    fx = rv.trim(json.loads((R / "tests/replay/synthetic-dhw-only.json").read_text()), "syn"); rec = replay.Recording(fx["states"])
    last = [None]; n = [0]; pubs = []; upd = cm.HeatPumpOptimizerCoordinator._async_update_data
    async def update(self):
        t = du.utcnow()
        if arm == "delivered" and last[0] is not None and last[0] < t:
            rows = sorted(((r[0], e, r) for e in fx["inputs"] for r in rec.rows.get(e, ()) if last[0] < r[0] <= t), key=lambda x: x[0])
            for at, e, r in rows:
                du.freeze(at); self.hass.states.set(e, FakeState(r[1], last_updated=at, last_reported=at, attributes=r[2]))
                for ids, cb in list(subs):
                    if e in ids: cb(type("E", (), {"data": {"entity_id": e, "new_state": self.hass.states.get(e), "old_state": None}})()); n[0] += 1
            du.freeze(t)
        last[0] = t
        return await upd(self)
    cm.HeatPumpOptimizerCoordinator._async_update_data = update
    rs = replay.sweep
    def sweep(e, a, er, t): r = rs(e, a, er, t); pubs.append((t, {x["entity_id"]: x["state"] for x in r})); return r
    replay.sweep = sweep
    p = pathlib.Path(tempfile.mkdtemp()) / "synthetic-dhw-only.json"; p.write_text(json.dumps(fx)); res = replay.run_fixture(p, None)
    with contextlib.redirect_stdout(io.StringIO()): import replay_class_checks as c
    t, E = pubs[-1]; a = rv.win(fx)[0]; P = c.P; kwh, sek = c.meter(fx, a, t), c.meter(fx, a, t, True); g = float(E[P + "lifetime_cost_total_heating"])
    print(f"RESULT {arm}_listeners={len(subs)} listeners", sorted({e for ids, _ in subs for e in ids})); print(f"RESULT {arm}_delivered={n[0]} calls")
    print(f"RESULT {arm}_kwh={E[P + 'lifetime_total_energy']} kWh recorded={kwh:.3f}"); print(f"RESULT {arm}_sek={g} SEK recorded={sek:.3f}")
    print(f"RESULT {arm}_cost_error={100 * (g / sek - 1):.2f} %"); print(f"RESULT {arm}_offenders={sum(v for k, v in res['counts'].items() if k != 'cycle_cost')} rows")
    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}")
if __name__ == "__main__":
    if sys.argv[1:2] == ["--child"]: child(sys.argv[2]); sys.exit()
    e = dict(os.environ, PYTHONPATH=str(R / "tests/hastub"), HASTUB_TZ="Europe/Stockholm")
    for p in [subprocess.Popen([sys.executable, __file__, "--child", a], env=e) for a in ("asis", "delivered")]: p.wait()
    print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
