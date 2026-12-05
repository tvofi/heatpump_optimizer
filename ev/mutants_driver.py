import subprocess, sys, shutil, os, tempfile
SRC = "/home/user/wt"
B = "custom_components/heatpump_optimizer/"
M = [
 ("M1 _zero_blocked full-block heat_pump_on dropped", B+"boost.py", '        action["heat_pump_on"] = False\n        action["mode"] = "idle"', '        pass'),
 ("M2 full_block ignores held_off", B+"boost.py", 'if channel not in self.blocked or channel in self.held_off:', 'if channel not in self.blocked:'),
 ("M3 supply_link OFF over cooling dropped", B+"boost.py", '            out = False\n            held.cool_off = marked or switch_on is True', '            held.cool_off = marked or switch_on is True'),
 ("M4 supply_link marks regardless of switch", B+"boost.py", 'held.cool_off = marked or switch_on is True', 'held.cool_off = True'),
 ("M5 supply_link no ON at end", B+"boost.py", '        elif value is None:\n            out = True', '        elif value is None:\n            out = None'),
 ("M6 supply_link mark never cleared", B+"boost.py", '        if not cooling or switch_on is True:\n            held.cool_off = False', '        if False:\n            held.cool_off = False'),
 ("M7 hold_off min ignored", B+"boost.py", 'elif utc_elapsed_seconds(now, prior[1]) >= HOLD_OFF_MIN.total_seconds():', 'elif True:'),
 ("M8 hold_off since reset each cycle", B+"boost.py", 'held.held_off[channel] = (why, prior[1])', 'held.held_off[channel] = (why, now)'),
 ("M9 set_block ALL only space", B+"boost.py", 'channels = (CHANNELS if has_hot_water(coord) else (CHANNEL_SPACE,)) if channel == CHANNEL_ALL else (channel,)', 'channels = ((CHANNEL_SPACE,)) if channel == CHANNEL_ALL else (channel,)'),
 ("M10 learner freeze drops block", B+"boost.py", 'or CHANNEL_SPACE in held.until or CHANNEL_SPACE in held.blocked:', 'or CHANNEL_SPACE in held.until:'),
 ("M11 block_link no persist", B+"supply_hold.py", '        boost.persist_soon(coord)', '        pass'),
 ("M12 restore cool_off dropped", B+"boost.py", 'held.cool_off = raw.get("block_cool_off") is True', 'held.cool_off = False'),
 ("M13 store cool_off dropped", B+"boost.py", '    if held.cool_off:\n        payload["block_cool_off"] = True', '    pass'),
 ("M14 _block_ended no settle", B+"boost.py", '        if channel == CHANNEL_SPACE:\n            self.settle(end, since)', '        pass'),
 ("M15 tankless channels", B+"boost.py", 'held.channels = CHANNELS if has_hot_water(coord) else (CHANNEL_SPACE,)', 'held.channels = CHANNELS'),
 ("M16 refuse_block_shape all w/o block passes", B+"services.py", '    if (channel == boost.CHANNEL_ALL) != block:\n        _refuse_block_shape(call, channel, block)', '    pass'),
 ("M17 restore block length dropped", B+"boost.py", '    if length != _BLOCK_LEAD:\n        held.block_length[channel] = length\n    held._expire_one', '    held._expire_one'),
 ("M18 step_supply full block ignored", B+"pump_arbiter.py", 'if boosts.full_block(now) or boosts.active(', 'if boosts.active('),
 ("M19 _set_blocked no end of running block", B+"boost.py", '        if channel in self.blocked:\n            # A re-press or cancel ends the running block where it stands.\n            self._block_ended(channel, now, self.started(channel, block=True))', '        if channel in self.blocked and not active:\n            self.blocked.pop(channel)'),
 ("M20 switch held_off attr dropped", B+"switch.py", '            window["block_release"] = held_off[0]', '            pass'),
 ("M21 ecl_min not written", B+"boost.py", '            action["displace_value"] = ecl_min', '            pass'),
 ("M22 block extend cap", B+"boost.py", '        if utc_elapsed_seconds(until, cap) > 0:\n            until = cap', '        pass'),
]
CMDS = ["python3 tests/block_duty.py", "python3 tests/boost_duration.py", "python3 tests/features.py", "node tests/card.mjs"]
sel = sys.argv[1:] or None
base = tempfile.mkdtemp()
subprocess.run(f"git -C {SRC} archive HEAD | tar -x -C {base}", shell=True, check=True)
env = dict(os.environ, PYTHONPATH="tests/hastub")
for name, path, old, new in M:
    if sel and name.split()[0] not in sel: continue
    p = os.path.join(base, path); txt = open(p).read()
    n = txt.count(old)
    if n != 1: print(f"{name}: SITE-COUNT {n}", flush=True); continue
    open(p, "w").write(txt.replace(old, new))
    res = []
    for c in CMDS[:2]:
        r = subprocess.run(c, shell=True, cwd=base, env=env, capture_output=True, text=True, timeout=900)
        res.append(f"{c.split()[-1]}:rc={r.returncode}")
        if r.returncode: break
    open(p, "w").write(txt)
    killed = any(not x.endswith("rc=0") for x in res)
    print(f"{'KILLED' if killed else 'SURVIVED'} {name} [{' '.join(res)}]", flush=True)
