"""Reviewer's own checks of the pure prototypes: due() and cold_watch.step(). usage: rule.py <spike dir>"""
import sys; sys.path.insert(0,sys.argv[1])
from datetime import datetime,timedelta
import messages as m, cold_watch as c
def day(events):
    """feed successive standing sets, keep `told` as Outbox does; return what is told"""
    told={}; out=[]
    for st in events:
        new=m.due(st,told); told={k:v for k,v in told.items() if k in st}|{k:st[k] for k in new}; out.append(new)
    return out
for name,base,new in [("no room sensor, outdoor sensor dies","cold_unwatched","input_stale:outdoor_temp_entity"),
  ("accuracy drift up, plan goes stale","accuracy_drift","plan_stale"),
  ("one dead sensor, a second dies","input_stale:a","input_stale:b"),
  ("dhw setting notice up, tank floor breached","dhw_x","plan_below_hot_water_floor"),
  ("price notice a up, price feed stale","price_x","price_feed_stale"),
  ("NULL: other group","price_x","plan_stale")]:
    print(f"{name:48s} told at each step:",day([{base:'up'},{base:'up',new:'k'},{base:'up',new:'k'}]))
z=datetime(2026,1,1)
def first(seq,mins=10):
    s=c.Cold()
    for i,(r,f,h) in enumerate(seq):
        s=c.step(s,z+timedelta(minutes=mins*i),r,f,h)
        if s.standing: return round(i*mins/60,1)
# dead pump: room falls .1 K/h for 20 days from 20, windows of 1 h every p hours
for p in (3,4,5,6,8,24):
    print("dead pump, 1 h Off window every",p,"h: alarm after",first([(max(5,20-.1*i/6),20.,(i//6)%p!=0) for i in range(6*24*20)]),"h")
print("NULL dead pump, no window:",first([(max(5,20-.1*i/6),20.,True) for i in range(6*24*20)]))
# one bad reading, silence, one bad reading
for gap in (3,4.5,10):
    n=int(gap*6); print("21 C house, one 12 C reading, silent",gap,"h, one 12 C reading: alarm at",first([(21.,20.,True)]*30+[(12.,20.,True)]+[(None,20.,True)]*n+[(12.,20.,True)]+[(21.,20.,True)]*9))
# restart of a standing alarm: floors only kept
s=c.Cold()
for i in range(6*60): s=c.step(s,z+timedelta(minutes=10*i),16.,20.)
r=c.step(c.Cold(floors=s.floors),z+timedelta(minutes=10*360),16.,20.)
print("cold house standing before restart",s.standing,"| first cycle after, floors kept as the note says",r.standing)
