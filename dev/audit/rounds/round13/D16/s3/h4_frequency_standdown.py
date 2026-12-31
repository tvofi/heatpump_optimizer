"""D16-s3-04. Metric: of 24 cycles after the reported frequency follows its set-point again, those in which the
register still holds the stood-down command, neither handed back nor written (stranded_cycles).
Key: the register's delivered state against its reading before the first write, and the writes that reach it.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux x86_64 4-vCPU cloud box. Run from the export root:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h4_frequency_standdown.py [--perturb]
Expected: stranded_cycles=24, latched=1, null_stranded_cycles=0; exact. --perturb: stranded_cycles=0.
Hooks heatpump_optimizer.freq_control:FrequencyWatchdog.note_report, coordinator:_observe_frequency, _async_hand_back.
Perturbation: a tripped watchdog hands the register back through off_restore on the cycle's hand-back."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import *
from heatpump_optimizer import coordinator as cm, number_restore

PERTURB = "--perturb" in sys.argv
DIVERGENT = 6


async def cycle(c, hass, minute, want):
    await run_pass(c, minute=minute)
    c._current_action.update(power=1.5, dhw_power=0.0)
    P.learners_of(c).freq_map.recommend = lambda *_a, **_k: want
    c._freq_last_write = None
    await c._command_frequency()
    calls = P._r11ar_settle(hass)
    c._observe_frequency()
    await cm._async_hand_back(c)
    if PERTURB and c._freq_fallback:
        await off_restore.async_restore(hass, c.entry, c.effective_config, "stood_down",
                                        only={number_restore.FREQUENCY_RESTORE: True})
    return n(calls + P._r11ar_settle(hass), "number.freq")


async def drive(diverge):
    hass, entry = plant(None, compressor_freq_sensor="sensor.hz")
    hass.states.set("sensor.hz", FakeState("45", unit="Hz"))
    base = hass.states.get("number.freq").state
    c = await start(hass, entry)
    stranded = 0
    for i in range(DIVERGENT + 24):
        after = i >= DIVERGENT
        reg = hass.states.get("number.freq")
        hass.states.get("sensor.hz").state = "85" if diverge and not after else reg.state
        wrote = await cycle(c, hass, 4 + 4 * i if i < 25 else 104 + (i - 25), 45.0 if not after else 60.0)
        stranded += after and not wrote and norm(reg.state) not in (norm(base), 60.0)
    P.learners_of(c)
    return hass, entry, c, base, stranded


async def scenario(diverge):
    hass, entry, c, base, stranded = await drive(diverge)
    stored = cm._learned_payload(c)["freq_fallback"] if hasattr(cm, "_learned_payload") else c._freq_fallback
    return stranded, c._freq_fallback, c._freq_mode(), hass.states.get("number.freq").state, base, stored


if __name__ == "__main__":
    t = clocks()
    got, null = run(scenario(True)), run(scenario(False))
    print("   diverged: stranded, latched, mode, register, baseline, stored =", got)
    print("   null    :", null)
    print(f"RESULT stranded_cycles={got[0]} cycles")
    print(f"RESULT latched={int(got[1])} flag")
    print(f"RESULT null_stranded_cycles={null[0]} cycles")
    tail(t)
