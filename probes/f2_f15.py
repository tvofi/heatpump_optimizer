"""Two questions on both trees.

snap: a learner snapshot whose hot-water rate had no sample (the configured one) restored over a rate learned since.
drift: the drift watch of a house on its plan whose online flag drops for 20 s every H hours, never at a read.
"""
import asyncio
import os
import sys
from datetime import timedelta

sys.path[:0] = ["tests", "custom_components", os.path.dirname(os.path.abspath(__file__))]
import fixer_harness as fh  # noqa: E402
from homeassistant.util import dt as dt_mod  # noqa: E402


def snap():
    rig = fh.Rig()
    d = rig.co._dhw_learner
    fresh = d.payload()  # the weekly snapshot of a young install
    d.standby.apply(1.4)
    d.standby.samples = 40  # learned since, and the drift watch now rolls the learners back
    rig.co._learned.buffer_cooling_samples = getattr(rig.co._learned, "buffer_cooling_samples", 0)
    d.apply_payload(fresh)
    print(f"snapshot: rate in it {fresh.get('cooling_rate')}, samples in it {fresh.get('cooling_samples')}; "
          f"learned since 1.4; after the restore rate {d.standby.rate}, samples {d.standby.samples}")


def drift(every_h, days=6):  # the plan decides the pump's heat, so the 12 h promises are judged
    rig = fh.Rig(pump_duty_mode="control")
    acc = rig.co._accuracy
    settled, old = [], acc.drift.note
    acc.drift.note = lambda day, err: (settled.append(day), old(day, err))[1]
    for i in range(int(days * 48)):
        rig.cycle()
        room = rig.state.room_temperature
        acc.note_lead_prediction(rig.t + timedelta(hours=12), 12.0, room)
        acc.note_lead_prediction(rig.t + timedelta(hours=1), 1.0, room)
        if every_h and (i * 0.5) % every_h == 0.0 and i:
            rig.flag("offline", True, rig.t + timedelta(minutes=10))
            rig.flag("offline", False, rig.t + timedelta(minutes=10, seconds=20))
        rig.interval(None)
    rig.cycle()
    by_day = {}
    for day in settled:
        by_day[str(day)[-2:]] = by_day.get(str(day)[-2:], 0) + 1
    print(f"drift, 20 s offline every {every_h or 'never'} h: promises judged {len(settled)} {by_day}, lead {acc.drift.lead_h}, "
          f"house {rig.co._learned.house_heat_loss_samples}")


if sys.argv[1] == "snap":
    snap()
else:
    for h in map(float, sys.argv[2:]):
        drift(h)
