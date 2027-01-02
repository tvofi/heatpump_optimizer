"""Blueprint mutants, by name, in the tree given: each puts one old fault back."""
import pathlib, sys
T=pathlib.Path(sys.argv[1])/"blueprints/automation"
EV,ECO,PLAN=T/"charge_ev_from_grid_headroom.yaml",T/"economy_mode_on_price_peak.yaml",T/"notify_on_manual_plan.yaml"
def sub(p,old,new):
    t=p.read_text(); assert t.count(old)==1,(p.name,old,t.count(old)); p.write_text(t.replace(old,new))
def ev_never_stops(): sub(EV,"{{ is_state(charger_switch, 'on')\n","{{ false and is_state(charger_switch, 'on')\n")
def ev_power_without_default(): sub(EV,"      default: 11\n","")
def ev_starts_without_a_house_meter(): sub(EV,"            and new.attributes.get('baseline_source') == 'house meter'\n","")
def ev_ignores_the_charger_power(): sub(EV,"{{ [start_above_kw, charger_power_kw + stop_below_kw] | max }}","{{ start_above_kw }}")
def economy_never_returns():
    import re
    t=ECO.read_text(); i=t.index("id: price_back_down"); j=t.index("{{",i); ECO.write_text(t[:j]+"{{ false and "+t[j+2:])
def economy_below_the_level():
    t=ECO.read_text(); i=t.index("id: price_high"); k=t.index("day_rank",i); m=t.index(">=",k); ECO.write_text(t[:m]+"<"+t[m+2:])
ALL={k:v for k,v in globals().items() if callable(v) and k not in("sub",)}
for n in sys.argv[2:]: ALL[n]()
