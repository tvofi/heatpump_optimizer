"""The per-step rules of a wish, on the objects alone: F1, F2, F6, F9, F10, F13 and the press record."""
import sys; sys.path[:0]=['tests/hastub','tests','.']
from datetime import datetime, timedelta, timezone
from dataclasses import replace
from types import SimpleNamespace as NS
from custom_components.heatpump_optimizer import thermostat as th, boost, wishes as w, optimizer as O, mixing_valve as mv
from custom_components.heatpump_optimizer.comfort_floor import Asked
from custom_components.heatpump_optimizer.zone_solver import zone_configs, ZoneComfort
import inspect
UTC=timezone.utc
C=O.OptimizationConfig(comfort_temp_day=21.,comfort_temp_night=19.5,target_temp=21.,min_temp=18.,max_temp=25.,day_start_hour=7,day_end_hour=22)
at=lambda d,h,m=0: datetime(2026,1,d,h,m,tzinfo=UTC)
def fig(c,t): 
    h=t.hour+t.minute/60; return round(c.get_comfort_temp(h,t),2), round(c.get_temp_bounds(h,t)[0],2)
def turned(v,now,until=None,c=C,mode='auto'):
    s=boost.BoostState(); th.settle(s,c,mode,v,'house',now,until); return s, replace(c,asked=th.asked_of(s.book,c))
_,c=turned(21.,at(14,12),at(14,22)); print('F1 21 until 22 at a shown 21: 15h',fig(c,at(14,15)),'| 22:00',fig(c,at(14,22)))
_,c=turned(21.,at(14,22,30)); print('F1 21 for good at night: 23h',fig(c,at(14,23)),'| next 14h',fig(c,at(15,14)))
s,c=turned(20.5,at(14,12)); print('F9 down to 20.5 by day: 14h shown',th.shown_c(c,at(14,14),'auto'),fig(c,at(14,14)),'| 03h shown',th.shown_c(c,at(15,3),'auto'),fig(c,at(15,3)),'comfort mode',th.shown_c(c,at(15,3),'comfort'))
r=th.settle(s,c,'auto',20.5,'house',at(15,3),None,dial=True); c2=replace(c,asked=th.asked_of(s.book,c)); print('   then 20.5 dialled at 03h:',[x.value for x in r or ()],'shown',th.shown_c(c2,at(15,3),'auto'))
print('F10 tonight at 12:00',th.next_end(C,at(14,12),'tonight'),'| at 22:30',th.next_end(C,at(14,22,30),'tonight'),'| tomorrow at 22:30',th.next_end(C,at(14,22,30),'tomorrow_morning'),'| at 02:00',th.next_end(C,at(14,2),'tomorrow_morning'))
m=at(14,22); print('F2 echo 20 at 19.5',th.is_echo(20.,19.5,m,m+timedelta(seconds=5)),'| 21.5 at 21',th.is_echo(21.5,21.,m,m),'| 20 at 21',th.is_echo(20.,21.,m,m),'| late',th.is_echo(20.,19.5,m,m+timedelta(seconds=61)))
_,c=turned(23.,at(14,12)); c=replace(c,asked_top_c=21.); print('F13 23 asked, hand valve at 21: 15h',fig(c,at(14,15)),'| 03h',fig(c,at(15,3)))
for mode,wr,t in (('manual',False,21.),('smart_read',False,21.),('smart_write',True,21.),('smart_write',False,21.),('manual',False,0.),('none',False,21.)):
    print('   valve',mode,wr,t,'->',mv.wish_top_c(NS(mixing_valve_mode=mode,valve_write_configured=wr,mixing_valve_target=t)))
print(inspect.signature(ZoneComfort))
print('F6 house 21/19.5; rooms living 21/19.5, office 21/17, bath 22/22, bedroom 18/17, hall without emitter 20/20')
Z=(ZoneComfort('living',('a',),21.,19.5,18.,25.),ZoneComfort('office',('b',),21.,17.,16.,25.),ZoneComfort('bath',('c',),22.,22.,18.,26.),ZoneComfort('bed',('d',),18.,17.,15.,25.),ZoneComfort('hall',('e',),20.,20.,15.,25.,heated=False))
H=replace(C,zones=Z)
def table(c,t): return [fig(own,t) for own in zone_configs(c)]
for name,v,t0,until in (('nothing',None,at(14,2),None),('up to 20.5 at 02h',20.5,at(14,2),None),('down to 18.5 at 02h',18.5,at(14,2),None),('up to 23 by day',23.,at(14,12),None),('21 by day, no step up',21.,at(14,12),None),('down to 20 by day',20.,at(14,12),None)):
    c=H if v is None else turned(v,t0,until,H)[1]
    print(f'  {name:22s} 03h {table(c,at(15,3))}\n  {"":22s} 15h {table(c,at(14,15))} lasting {[o.lasting_target() for o in zone_configs(c)]}')
s,c=turned(23.,at(14,12),None,H); th.settle(s,c,'auto',20.,'zone_office' if False else th.zone_place('office'),at(14,13)); c=replace(H,asked=th.asked_of(s.book,H)); print('  house 23, then office 20:',table(c,at(14,15)))
print('  house again 22 takes', [x.target for x in th.settle(s,c,'auto',22.,'house',at(14,14))])
for warm,days in ((True,(1,2,3)),(True,(1,8,15)),(True,(1,9,10)),(True,(1,1,1,2))):
    d={}; print('habit',days,[ (th.note_press(d,'house',warm,at(x,12)),dict(d)) for x in days])
d={}; print('habit mixed',[th.note_press(d,'house',x,at(i+1,12)) for i,x in enumerate((True,True,False,True,True,True))],d)
print('rest of the day pressed 12:07:', th.rest_of(C,at(14,12,7)),'| 21:33:', th.rest_of(C,at(14,21,33)))
