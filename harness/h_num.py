import math
from custom_components.heatpump_optimizer import accuracy as a, draw_range as d
lim=d.FOLLOW_SLOPE_MIN*math.log(d.FOLLOW_ASK_SPAN)
for s in(1,-1):
    x=math.exp(s*lim); 
    for _ in range(50): x=math.nextafter(x,0)
    hit=0
    for _ in range(100):
        hit+= s*math.log(x)==lim; x=math.nextafter(x,9)
    print("S014 coin",s,"ties",hit)
for c in(1.15,.85):
    x=c
    for _ in range(50): x=math.nextafter(x,0)
    hit=0
    for _ in range(100): hit+=abs(x-1.0)==a.COP_ASK_TOLERANCE; x=math.nextafter(x,9)
    print("S016",c,"ties",hit)
for raw in(None,"",0,0.0,-0.0,False,[],{}): print("S003",repr(raw),a.AccuracySample.from_dict({"t":raw}))
for raw in(None,1,"x",[],[1],True,1.5,{}): print("S011",repr(raw),a._stored_promise(raw))
