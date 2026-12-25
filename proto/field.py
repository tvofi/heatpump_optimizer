"""Field figures of the MFS 600 S (#3225, #3398 comment) against one node and two nodes. All inputs published."""
import numpy as np
Cw=1.163e-3; V=572.; room=20.
# standing loss 3.1 kWh/d, DIN test 65 C store / 20 C room
UA=3.1/24/45*1000   # W/K
print('UA W/K %.2f'%UA)
# upper zone: overnight 0.15 K/h at 51 C, lower 25 C
for f in (.35,.45,.5,.6):
    C=Cw*V*f*1000
    P=.15*C; shell=UA*f*(51-room)
    print('f',f,'upper loss W %.1f shell %.1f  left for exchange %.1f W -> k %.2f W/K'%(P,shell,P-shell,(P-shell)/26))
# one node: the same published events
for name,top0,bot0,heat in (('heating run: bottom +2.4 K',45,25.4,None),):
    for f in (.35,.5):
        q=2.4*Cw*V*(1-f)
        print(name,'f',f,'heat into lower %.2f kWh; one node lifts top AND bottom by %.2f K; two nodes: top 0, bottom 2.4'%(q,q/(Cw*V)))
for f in (.35,.5):
    q=(51-43)*Cw*V*f
    print('charge 43->51 top, bottom <1: f',f,'%.2f kWh; one node +%.2f K both'%(q,q/(Cw*V)))
