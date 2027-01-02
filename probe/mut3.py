"""Blueprint mutants for the files as they stand from 19f5c554da2f on: mut3.py <tree> <name>..., 'list' prints the names."""
import pathlib, sys
T=pathlib.Path(sys.argv[1])/"blueprints/automation"
EV,ECO=T/"charge_ev_from_grid_headroom.yaml",T/"economy_mode_on_price_peak.yaml"
def sub(a,b,n=1):
    def go(t):
        assert t.count(a)>=1,a
        return t.replace(a,b) if n==0 else t.replace(a,b,n)
    return go
def swap(a,b): return lambda t:(t.replace(a,"@@").replace(b,a).replace("@@",b))
M={
 "ev_power_without_default":(EV,sub("      default: 11\n","")),
 "ev_no_stop_without_a_meter":(EV,sub("\n            or trigger.to_state.attributes.get('baseline_source') != 'house meter') }}",") }}")),
 "ev_starts_without_a_meter":(EV,sub("            and new.attributes.get('baseline_source') == 'house meter'\n","")),
 "ev_ignores_the_charger_power":(EV,sub("{{ [start_above_kw, charger_power_kw + stop_below_kw] | max }}","{{ start_above_kw }}")),
 "ev_stop_switches_on":(EV,sub("service: switch.turn_off","service: switch.turn_on")),
 "economy_below_the_level":(ECO,sub("rank * 100 >= day_high_share","rank * 100 < day_high_share",0)),
 "economy_returns_above_the_level":(ECO,sub("rank * 100 <= day_low_share","rank * 100 > day_low_share",0)),
 "economy_modes_swapped":(ECO,swap('mode: "{{ expensive_mode }}"','mode: "{{ normal_mode }}"')),
 "economy_return_branch_gone":(ECO,sub('"{{ cheap_now and not cheap_before }}"','"{{ dear_now and not dear_before }}"')),
 "economy_low_share_40":(ECO,sub("      default: 65\n","      default: 40\n")),
 "economy_now_reads_before":(ECO,sub("{% set s = trigger.to_state","{% set s = trigger.from_state",0)),
 "economy_before_reads_now":(ECO,sub("{% set s = trigger.from_state","{% set s = trigger.to_state",0)),
 "economy_start_counts_as_state":(ECO,sub("else states[price_sensor] %}","else none %}",0)),
 "economy_fixed_price_turned_round":(ECO,sub("s.state | float > price_high","s.state | float < price_high",0)),
 "economy_fixed_return_turned_round":(ECO,sub("s.state | float < price_back_down","s.state | float > price_back_down",0)),
 "economy_fixed_price_unused":(ECO,sub("if price_high > 0","if price_high < 0",0)),
 "economy_no_day_rank_read":(ECO,sub("s.attributes.get('day_rank')","s.attributes.get('dayrank')",0)),
}
if sys.argv[2]=="list": print(*M); sys.exit()
for n in sys.argv[2:]:
    p,f=M[n]; t=p.read_text(); u=f(t); assert u!=t,n; p.write_text(u)
