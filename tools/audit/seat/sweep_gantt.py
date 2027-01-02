#!/usr/bin/env python3
"""Compare the live state against the plan's Gantt and print each unacknowledged slip.

sweep_gantt.py --plan PLAN.json --baseline BASE.json --acks ACKS.txt --roster ROSTER.json
               --open-prs PRS.json (--handoffs REFS.txt | --handoff-rows ROWS.tsv)
               (--fired LEDGER.txt) [--now ISO]
sweep_gantt.py --self-test

Owner ruling (tvofi 2026-11-01): each time the plan html is updated, compare the
real state against the gantt, mechanically if possible, and surface slips to act on,
defer or accept. Owner ruling (2026-11-06): a handoff already in main is not work in
flight, and an old fire line kept a finished group busy, so BOTH busy inputs are
bounded to the last 12 h (LIVE_H) before they count:
  live_handoffs(rows, now)  keeps a `<sha> <ref> <committer-unix>` row only when its
                            tip was committed within 12 h (merged or squashed
                            handoffs keep old tips) and returns the refs;
  recent_fired(lines, now)  keeps a ledger line only when its leading UTC stamp is
                            within 12 h.
`--handoffs` takes a file of refs, unfiltered; `--handoff-rows` takes the rows and
`--fired` the ledger, and both apply the 12 h filter here, so the beat's `gantt` row
(`beat_jobs.py`) holds no second copy of them: this file is their one owner.

Slip kinds, one line each, `GANTT-SLIP <KEY> <detail>`:
  IDLE:<group>     the plan starts the group by now (+GRACE) and nothing is working on it:
                   no open PR, no handoff ref, no FIRED line naming its topic or group.
                   A critical-path group is tagged CP.
  LATE:<group>     its planned finish moved more than GROUP_H hours past the baseline's.
  CLOSURE          the plan's closure moved more than CLOSURE_H hours past the baseline's.
The baseline is the plan as last accepted; a missing baseline is seeded from --plan.

Acks file, one per line: `<ISO> <KEY> act|defer [until=<ISO>] <reason>` or
`<ISO> <KEY> accept value=<ISO> <reason>`.
  act / defer   silence KEY until `until` (default: 6 h after the ack's own time).
  accept        names the forecast it accepts (CLOSURE: the plan's closure; LATE:g:
                that group's finish). While the forecast is at or before `value`
                (accept_holds) it silences KEY and re-baselines it (LATE: that group's
                finish; CLOSURE: the whole plan); a forecast past `value` lapses it, and
                the slip prints against the last folded baseline. An accept with no
                `value=`, or on IDLE:g (no forecast to lapse on), holds nothing and prints
                one `GANTT-ACK-STALE <KEY> ...: not honoured` line per run.
"""
import argparse, datetime as dt, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import owed_watch  # noqa: E402 -- the fire ledger's one stamp grammar (owed_watch.fire_stamp)
import roster_lib  # noqa: E402

GRACE_MIN = 60
GROUP_H = 6.0
CLOSURE_H = 2.0
ACT_DEFAULT_H = 6.0
CLOSED_STAGES = {"done", "rca-done"}
LIVE_H = 12.0


def ts(s):
    return dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%MZ")


def topic_of(name, group):
    br = ((group or {}).get("resume") or {}).get("branch") or ""
    t = br.split("/", 1)[1] if "/" in br else br
    if t:
        return t
    return "r10-" + name[len("R10-"):].lower() if name.startswith("R10-") else name.lower()


def live_handoffs(rows, now):
    """`<sha>\\t<ref>\\t<committer-unix>` rows -> refs whose tip is at most LIVE_H old."""
    cut = now.timestamp() - LIVE_H * 3600
    out = []
    for r in rows:
        p = r.split("\t")
        if len(p) >= 3 and p[2].strip().isdigit() and int(p[2]) >= cut:
            out.append(p[1])
    return out


def recent_fired(lines, now):
    """Ledger lines whose leading stamp (`owed_watch.fire_stamp`) is at most LIVE_H old."""
    cut = now - dt.timedelta(hours=LIVE_H)
    return [l for l in lines if (w := owed_watch.fire_stamp(l)) and w >= cut]


def accept_holds(value, forecast):
    """An accept holds while the forecast is at or before the value it accepted."""
    return bool(value and forecast) and ts(forecast) <= ts(value)


def forecast_of(key, plan):
    """The plan's forecast an accept on KEY names: CLOSURE the closure, LATE:g g's finish."""
    if key == "CLOSURE":
        return plan["summary"]["closure"]
    return plan["groups"].get(key[5:], {}).get("finish") if key.startswith("LATE:") else None


def read_acks(lines, now):
    """(live {key: until}, accepted {key: value or None}); the last accept per key wins."""
    live, accepted = {}, {}
    for ln in lines:
        p = ln.split()
        if len(p) < 3 or p[2] not in ("act", "defer", "accept"):
            continue
        at, key, verb = ts(p[0]), p[1], p[2]
        if verb == "accept":
            m = re.search(r"\bvalue=(\S+)", ln)
            accepted[key] = m.group(1) if m else None
            continue
        m = re.search(r"until=(\S+)", ln)
        until = ts(m.group(1)) if m else at + dt.timedelta(hours=ACT_DEFAULT_H)
        if until > now:
            live[key] = until
    return live, accepted


def stale_acks(accepted):
    """One GANTT-ACK-STALE line per accept that can hold nothing."""
    out = []
    for key, value in sorted(accepted.items()):
        if key.startswith("IDLE:"):
            out.append(f"GANTT-ACK-STALE {key} accept on IDLE has no forecast to lapse on: not honoured (act|defer until= cover IDLE)")
        elif not value:
            out.append(f"GANTT-ACK-STALE {key} accept carries no value=: not honoured")
    return out


def hours(a, b):
    return (ts(b) - ts(a)).total_seconds() / 3600


def rebaseline(base, plan, accepted):
    """Fold each holding accept into a copy of the baseline; return (baseline, one line per fold)."""
    base, folds = json.loads(json.dumps(base)), []
    c = plan["summary"]["closure"]
    if c and not base["summary"]["closure"]:  # seeded while the plan had no closing date
        base["summary"]["closure"] = c
    if accept_holds(accepted.get("CLOSURE"), c) and base.get("accepted_closure") != c:
        old = base["summary"]["closure"]
        base = {"summary": dict(plan["summary"]), "groups": {n: {"finish": g.get("finish")} for n, g in plan["groups"].items()},
                "accepted_closure": c, "accepted": sorted(k for k, v in accepted.items() if accept_holds(v, forecast_of(k, plan)))}
        return base, [f"CLOSURE closure {iso(ts(old))} -> {iso(ts(c))} ({hours(old, c):+.1f} h)"]
    for key, value in sorted(accepted.items()):
        if key.startswith("LATE:"):
            n, f = key[5:], forecast_of(key, plan)
            old = base["groups"].get(n, {}).get("finish")
            if accept_holds(value, f) and old != f:
                base["groups"].setdefault(n, {})["finish"] = f
                base.setdefault("accepted_groups", {})[n] = f
                folds.append(f"{key} finish {iso(ts(old)) if old else 'none'} -> {iso(ts(f))}"
                             + (f" ({hours(old, f):+.1f} h)" if old else ""))
    return base, folds


def slips(plan, base, roster, open_prs, handoffs, fired, now):
    groups = {g["group"]: g for g in roster}
    cp = set(plan.get("critical_path") or [])
    out = []
    pr_titles = [p.get("title", "") for p in open_prs]
    for n, g in sorted(plan["groups"].items()):
        if g.get("done"):
            continue
        stage = ((groups.get(n) or {}).get("resume") or {}).get("stage")
        if stage in CLOSED_STAGES:
            continue
        start = g.get("start")
        if start and ts(start) <= now + dt.timedelta(minutes=GRACE_MIN):
            topic = topic_of(n, groups.get(n))
            busy = (any(n in t for t in pr_titles)
                    or any(r.endswith("/" + topic) or r.endswith("/" + topic + "-p2") or ("/" + topic + "-") in r for r in handoffs)
                    or any(n in f or topic in f for f in fired))
            if not busy:
                out.append((0 if n in cp else 1, f"IDLE:{n}", f"{'CP ' if n in cp else ''}planned start {iso(ts(start))}, stage {stage}, no PR, handoff or fire"))
        bf = (base.get("groups", {}).get(n) or {}).get("finish")
        if bf and g.get("finish"):
            h = (ts(g["finish"]) - ts(bf)).total_seconds() / 3600
            if h > GROUP_H:
                out.append((0 if n in cp else 2, f"LATE:{n}", f"{'CP ' if n in cp else ''}finish {iso(ts(g['finish']))}, {h:+.1f} h vs baseline {iso(ts(bf))}"))
    c, bc = plan["summary"]["closure"], base["summary"]["closure"]
    h = hours(bc, c) if c and bc else 0.0
    if not c:
        out.append((0, "CLOSURE", "no closing date: an input could not be read (plan.json closing.unread)"))
    if h > CLOSURE_H:
        out.append((0, "CLOSURE", f"closure {iso(ts(c))}, {h:+.1f} h vs baseline {iso(ts(bc))}"))
    return [(k, d) for _, k, d in sorted(out)]


def run(a):
    now = ts(a.now) if a.now else dt.datetime.now(dt.timezone.utc)
    plan = json.load(open(a.plan))
    try:
        base = json.load(open(a.baseline))
    except FileNotFoundError:
        base = {"summary": dict(plan["summary"]), "groups": {n: {"finish": g.get("finish")} for n, g in plan["groups"].items()},
                "seeded": iso(now)}
        json.dump(base, open(a.baseline, "w"), indent=1)
        print(f"GANTT-BASELINE seeded closure {base['summary']['closure']}")
    try:
        ack_lines = open(a.acks).read().splitlines()
    except FileNotFoundError:
        ack_lines = []
    live, accepted = read_acks(ack_lines, now)
    for ln in stale_acks(accepted):
        print(ln)
    base, folds = rebaseline(base, plan, accepted)
    if folds:
        json.dump(base, open(a.baseline, "w"), indent=1)
        print(f"GANTT-BASELINE re-baselined (accepted: {'; '.join(folds)})")
    roster = roster_lib.load_roster_file(a.roster)
    roster = roster["groups"] if isinstance(roster, dict) else roster
    prs = json.load(open(a.open_prs))
    if a.handoff_rows:
        handoffs = live_handoffs(open(a.handoff_rows).read().splitlines(), now)
    else:
        handoffs = [l.split()[-1] for l in open(a.handoffs).read().splitlines() if l.strip()]
    fired = [l for l in recent_fired(open(a.fired).read().splitlines(), now) if "FIRED" in l]
    n = 0
    for key, detail in slips(plan, base, roster, prs, handoffs, fired, now):
        if key in live or accept_holds(accepted.get(key), forecast_of(key, plan)):
            continue
        fc = forecast_of(key, plan)
        accept = f" or {iso(now)} {key} accept value={fc} <reason>" if fc else ""
        print(f"GANTT-SLIP {key} {detail} -> ack: {iso(now)} {key} act|defer [until=ISO] <reason>{accept} >> {a.acks}")
        n += 1
    return 0


def closure_lines(lines):
    """The lines about CLOSURE alone (a fold names it after `accepted:`)."""
    return [l for l in lines if l.split()[1] == "CLOSURE" or "accepted: CLOSURE" in l]


def gantt_run_lines(plan, base, acks, *closures, late=None, busy=True):
    """run() over temp files, once per closure in turn (one baseline file across runs); every printed line."""
    import contextlib, io, tempfile
    out = []
    with tempfile.TemporaryDirectory() as d:
        f = {k: Path(d) / k for k in ("plan", "base", "acks", "roster", "prs", "rows", "fired")}
        f["base"].write_text(json.dumps(base))
        f["acks"].write_text("\n".join(acks) + "\n")
        f["roster"].write_text(json.dumps([{"group": n, "resume": {"stage": "in-progress"}} for n in plan["groups"]]))
        f["prs"].write_text(json.dumps([{"title": n} for n in plan["groups"] if busy]))
        f["rows"].write_text("")
        f["fired"].write_text("")
        for c in closures:
            p = json.loads(json.dumps(plan))
            p["summary"]["closure"] = c
            if late:
                p["groups"]["G-LATER"]["finish"] = late
            f["plan"].write_text(json.dumps(p))
            a = argparse.Namespace(plan=f["plan"], baseline=f["base"], acks=f["acks"], roster=f["roster"], open_prs=f["prs"],
                                   handoffs=None, handoff_rows=f["rows"], fired=f["fired"], now="2026-11-01T18:00:00Z")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                run(a)
            out += buf.getvalue().splitlines()
    return out


def self_test():
    now = ts("2026-11-01T18:00:00Z")
    plan = {"critical_path": ["G-CP"], "summary": {"closure": "2026-11-05T04:00:00Z"},
            "groups": {"G-CP": {"start": "2026-11-01T17:00:00Z", "finish": "2026-11-02T04:00:00Z", "done": False},
                       "G-BUSY": {"start": "2026-11-01T17:00:00Z", "finish": "2026-11-02T04:00:00Z", "done": False},
                       "G-LATER": {"start": "2026-11-03T00:00:00Z", "finish": "2026-11-03T20:00:00Z", "done": False},
                       "G-DONE": {"start": None, "finish": None, "done": True}}}
    base = {"summary": {"closure": "2026-11-04T00:00:00Z"},
            "groups": {"G-CP": {"finish": "2026-11-02T04:00:00Z"}, "G-LATER": {"finish": "2026-11-03T08:00:00Z"}}}
    roster = [{"group": "G-CP", "resume": {"stage": "carries-open"}},
              {"group": "G-BUSY", "resume": {"stage": "in-progress", "branch": "handoff/r10-busy"}},
              {"group": "G-LATER", "resume": {"stage": "not-started"}}, {"group": "G-DONE", "resume": {"stage": "done"}}]
    got = dict(slips(plan, base, roster, [], ["x refs/heads/handoff/r10-busy"], [], now))
    want = {"IDLE:G-CP", "LATE:G-LATER", "CLOSURE"}
    assert set(got) == want, got
    assert got["IDLE:G-CP"].startswith("CP "), got
    # null control: the busy group is silent because of its handoff; remove it and it fires
    got2 = dict(slips(plan, base, roster, [], [], [], now))
    assert "IDLE:G-BUSY" in got2, got2
    # a FIRED line naming the group's topic also counts as busy
    got3 = dict(slips(plan, base, roster, [], [], ["2026-11-01T17:08:35Z FIRED G-CP p2"], now))
    assert "IDLE:G-CP" not in got3, got3
    # acks: act silences for 6 h by default, expired act does not, accept re-baselines
    live, acc = read_acks(["2026-11-01T17:30Z IDLE:G-CP act fixer firing",
                           "2026-11-01T08:00Z LATE:G-LATER defer waits on X",
                           "2026-11-01T17:40Z CLOSURE accept value=2026-11-05T04:00:00Z owner ruled"], now)
    assert "IDLE:G-CP" in live and "LATE:G-LATER" not in live and acc == {"CLOSURE": "2026-11-05T04:00:00Z"}, (live, acc)
    nb, ch = rebaseline(base, plan, acc)
    assert ch == ["CLOSURE closure 2026-11-04T00:00Z -> 2026-11-05T04:00Z (+28.0 h)"] and nb["summary"]["closure"] == plan["summary"]["closure"], ch
    assert "CLOSURE" not in dict(slips(plan, nb, roster, [], [], [], now))
    nb2, ch2 = rebaseline(base, plan, {"LATE:G-LATER": "2026-11-03T20:00:00Z"})
    assert ch2 and "LATE:G-LATER" not in dict(slips(plan, nb2, roster, [], [], [], now))
    # no closing date (replan could not read an input): said, never a crash, and the next date seeds the baseline
    dark = {**plan, "summary": {"closure": None}}
    assert dict(slips(dark, base, roster, [], [], [], now))["CLOSURE"].startswith("no closing date"), "dark"
    nb3, ch3 = rebaseline({**base, "summary": {"closure": None}}, plan, {})
    assert nb3["summary"]["closure"] == plan["summary"]["closure"] and not ch3, (nb3, ch3)
    assert "CLOSURE" not in dict(slips(plan, nb3, roster, [], [], [], now))
    # an accept lapses after the slip it accepted (R10-TICK-RESIDUE-P3): run() end to end, twice
    assert closure_lines(gantt_run_lines(plan, base, ["2026-11-01T17:40Z CLOSURE accept value=2026-11-04T00:00:00Z one day"],
                                         "2026-11-06T20:00:00Z"))[-1].startswith("GANTT-SLIP CLOSURE closure 2026-11-06T20:00Z, +68.0 h vs baseline 2026-11-04T00:00Z")
    X = "2026-11-05T04:00:00Z"
    acks = [f"2026-11-01T17:40Z CLOSURE accept value={X} slipped a day"]
    two = [l.split(" -> ack: ")[0] for l in closure_lines(gantt_run_lines(plan, base, acks, X, "2026-11-05T07:01:00Z"))]
    assert two == ["GANTT-BASELINE re-baselined (accepted: CLOSURE closure 2026-11-04T00:00Z -> 2026-11-05T04:00Z (+28.0 h))",
                   "GANTT-SLIP CLOSURE closure 2026-11-05T07:01Z, +3.0 h vs baseline 2026-11-05T04:00Z"], two
    # null control: a forecast at the value, then before it, folds and stays silent
    assert [l.split()[0] for l in closure_lines(gantt_run_lines(plan, base, acks, X, "2026-11-05T01:00:00Z"))] == ["GANTT-BASELINE", "GANTT-BASELINE"]
    # the same pair for LATE:g: its accept lapses past its value, and holds at it
    lacks = ["2026-11-01T17:40Z LATE:G-LATER accept value=2026-11-03T20:00:00Z"]
    assert "GANTT-SLIP LATE:G-LATER" in "".join(gantt_run_lines(plan, base, lacks, "2026-11-05T04:00:00Z", "2026-11-04T04:00:00Z", late="2026-11-04T04:00:00Z"))
    assert "GANTT-SLIP LATE:G-LATER" not in "".join(gantt_run_lines(plan, base, lacks, "2026-11-05T04:00:00Z", "2026-11-03T20:00:00Z"))
    # a value-less accept and an IDLE accept hold nothing: one STALE line each, and the slip still prints
    sl = gantt_run_lines(plan, base, ["2026-11-01T17:40Z CLOSURE accept owner ruled", "2026-11-01T17:41Z IDLE:G-CP accept x"], "2026-11-06T20:00:00Z", busy=False)
    assert sl[:2] == ["GANTT-ACK-STALE CLOSURE accept carries no value=: not honoured",
                      "GANTT-ACK-STALE IDLE:G-CP accept on IDLE has no forecast to lapse on: not honoured (act|defer until= cover IDLE)"], sl
    assert any(l.startswith("GANTT-SLIP CLOSURE ") for l in sl) and any(l.startswith("GANTT-SLIP IDLE:G-CP ") for l in sl), sl
    # 12 h filters (2026-11-06); a null control beside each: the same input inside the window counts
    now2 = ts("2026-11-06T12:00:00Z")
    hrs = lambda h: int(now2.timestamp() - h * 3600)
    rows = [f"aaa\trefs/heads/handoff/r10-old\t{hrs(13)}", f"bbb\trefs/heads/handoff/r10-new\t{hrs(11)}", "ccc\trefs/heads/x\tnotanumber"]
    assert live_handoffs(rows, now2) == ["refs/heads/handoff/r10-new"], live_handoffs(rows, now2)
    # null control: three hours earlier the same 13 h-old row is inside the window
    assert live_handoffs(rows, now2 - dt.timedelta(hours=3)) == ["refs/heads/handoff/r10-old", "refs/heads/handoff/r10-new"]
    led = ["2026-11-05T22:00:00Z FIRED G-A", "2026-11-06T03:00Z FIRED G-B", "2026-11-06T09:30:15Z FIRED G-C", "free text"]
    assert recent_fired(led, now2) == led[1:3], recent_fired(led, now2)
    assert recent_fired(led, now2 - dt.timedelta(hours=3)) == led[:3]
    # end to end: an old handoff row no longer keeps the CP group busy; a fresh one does
    plan3 = {"critical_path": ["G-CP"], "summary": {"closure": "2026-11-07T00:00:00Z"},
             "groups": {"G-CP": {"start": "2026-11-06T00:00:00Z", "finish": "2026-11-06T20:00:00Z", "done": False}}}
    base3 = {"summary": {"closure": "2026-11-07T00:00:00Z"}, "groups": {"G-CP": {"finish": "2026-11-06T20:00:00Z"}}}
    ros3 = [{"group": "G-CP", "resume": {"stage": "carries-open", "branch": "handoff/r10-cp"}}]
    old = live_handoffs([f"a\trefs/heads/handoff/r10-cp\t{hrs(30)}"], now2)
    fresh = live_handoffs([f"a\trefs/heads/handoff/r10-cp\t{hrs(2)}"], now2)
    assert "IDLE:G-CP" in dict(slips(plan3, base3, ros3, [], old, [], now2))
    assert "IDLE:G-CP" not in dict(slips(plan3, base3, ros3, [], fresh, [], now2))
    oldf = recent_fired(["2026-11-05T09:00:00Z FIRED r10-cp"], now2)
    newf = recent_fired(["2026-11-06T10:00:00Z FIRED r10-cp"], now2)
    assert "IDLE:G-CP" in dict(slips(plan3, base3, ros3, [], [], oldf, now2))
    assert "IDLE:G-CP" not in dict(slips(plan3, base3, ros3, [], [], newf, now2))
    # one stamp grammar: every ledger shape ages here exactly as owed_watch.fired stamps it
    # (P634's `FIRED `/`- FIRED ` leads, a Z-less stamp, seconds or none); the window stays LIVE_H
    shapes = [f"{lead}2026-11-{dhm}{sec}{z} FIRED G-S" for lead in ("", "- ", "FIRED ", "- FIRED ")
              for dhm in ("06T10:00", "05T20:30", "06T03:00") for sec in ("", ":15") for z in ("Z", "")] + [
              "FIRED no stamp G-S", "2026-13-06T10:00Z FIRED G-S"]
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".log", delete=False) as fh:
        fh.write("\n".join(shapes) + "\n")
    stamped = owed_watch.fired(fh.name)
    Path(fh.name).unlink()
    want = [l for w, l in stamped if w and w >= now2 - dt.timedelta(hours=LIVE_H)]
    assert recent_fired(shapes, now2) == want and len(want) == 32, (recent_fired(shapes, now2), want)
    # null control: the window is the caller's own; 20 h later owed_watch still stamps them, none is recent
    assert recent_fired(shapes, now2 + dt.timedelta(hours=20)) == [] and sum(w is not None for w, _ in stamped) == 48
    import inspect
    print(f"sweep_gantt self-test: {inspect.getsource(self_test).count(chr(10) + '    assert ')} checks, 0 failed")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for f in ("plan", "baseline", "acks", "roster", "open-prs", "handoffs", "handoff-rows", "fired", "now"):
        ap.add_argument("--" + f)
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    sys.exit(self_test() if a.self_test else run(a))
