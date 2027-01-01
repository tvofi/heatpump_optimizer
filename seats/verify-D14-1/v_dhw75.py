#!/usr/bin/env python3
"""Finding D14-s1-75, hot-water part. Metric: weekday samples counted over five ordinary weekdays, per number of midnight clock flaps (truth 5), and the blend weight they give.
Run (repo root): PYTHONPATH=tests/hastub python3 $HOME/verify-D14-1/v_dhw75.py"""
import os,sys,asyncio; sys.path.insert(0,os.getcwd())
from unittest import mock
from datetime import datetime as DT
from custom_components.heatpump_optimizer import dhw_learning as M, const
def run(flaps):
    l=M.DhwProfileLearner.__new__(M.DhwProfileLearner)
    l.hourly_profile=[1.]*24; l.profile_weekday=[1.]*24; l.profile_weekend=[1.]*24
    l.daytype_last_day=["",""]; l.daytype_samples=[0,0]; l.standby=mock.Mock(at=lambda _:.4); l.normalize_profile=lambda p:p; l._publish=lambda **k:None
    async def s(): pass
    l.async_save_profile=s
    for d in range(7,12):
        seq=[DT(2026,12,d,0,0,2)]+([DT(2026,12,d-1,23,59,58),DT(2026,12,d,0,0,5)] if 7<d<=7+flaps else [])+[DT(2026,12,d,12)]
        for t in seq:
            with mock.patch.object(M.dt_util,'now',lambda *a,t=t:t): asyncio.run(l.async_learn_usage(55.,2.,.5,t.hour,False,False))
    return l.daytype_samples[0]
for f in(0,1,2): n=run(f); print(f'RESULT flaps={f} weekday_samples={n} blend_weight={n/(n+const.DHW_DAYTYPE_BLEND_K):.3f}')
