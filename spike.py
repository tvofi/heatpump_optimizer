import re,json,glob
p='custom_components/heatpump_optimizer/config_flow.py'; s=open(p).read()
def sub(a,b,n=1):
    global s
    assert s.count(a)>=1 and (n is None or s.count(a)==n),(a[:70],s.count(a)); s=s.replace(a,b)
# 1 money: the row declares its bound, step and denominator; the currency is applied in one place
i=s.index('def _money('); j=s.index('def _room_source_preset_fill')
s=s[:i]+'''def _money(maximum: float, step: float, per: str = "", *, signed: bool = False) -> _ByHass:
    """A money row's widget: its SEK-sized maximum in the currency the figures
    are in (``figure_currency``: the feed's, else the instance's), scaled to it
    (#1657): 5 SEK/kWh left a 20 HUF/kWh fee unenterable."""
    def of(hass: HomeAssistant, current: Mapping[str, Any]) -> selector.NumberSelector:
        currency = figure_currency(hass, price_feed(current), current.get(ADOPTED_KEY))
        top = maximum * money_scale(currency)
        return _number(-top if signed else 0, top, step, f"{currency}{per}")
    return _ByHass(of)


'''+s[j:]
s,n=re.subn(r'_ByHass\(lambda hass, cur: _money\((\d+), ([\d.]+), hass, cur(?:, ("[^"]+"))?\)\)',lambda m:f"_money({m[1]}, {m[2]}{', '+m[3] if m[3] else ''})",s); assert n in (6,10),n; first=n
s,n=re.subn(r'(_F\("scenario_savings", CONF_SCENARIO_OFFSET, DEFAULT_SCENARIO_OFFSET, ).*\n',r'\1_money(10, 0.01, "/kWh", signed=True)),\n',s); assert n==1
if first==6: sub('DEFAULT_PRICE_SURCHARGE, _number(0.0, 2.0, 0.01)','DEFAULT_PRICE_SURCHARGE, _money(2, 0.01, "/kWh")')
if first==6: sub('DEFAULT_CYCLING_COST, _number(0, 10, 0.05)','DEFAULT_CYCLING_COST, _money(10, 0.05)')
if first==6: sub('DEFAULT_PEAK_TARIFF_PRICE, _number(0, 500, 1)','DEFAULT_PEAK_TARIFF_PRICE, _money(500, 1, "/kW")')
if first==6: sub('DEFAULT_PV_EXPORT_PRICE, _number(0, 10, 0.01)','DEFAULT_PV_EXPORT_PRICE, _money(10, 0.01, "/kWh")')
# 2 clearability
sub('class _ByHass(NamedTuple):','''class _Text(_Suggested):
    """A text the user can empty: suggested like ``_Suggested``, and stored as
    ``""`` when the submit leaves it out (``_blank_cleared_text``)."""


class _ByHass(NamedTuple):''')
for k,d in [('CONF_DHW_WINDOWS','DEFAULT_DHW_WINDOWS'),('CONF_HOLIDAY_DHW_WINDOWS',"''"),('CONF_PEAK_TARIFF_MONTHS','DEFAULT_PEAK_TARIFF_MONTHS'),('CONF_PEAK_TARIFF_HOURS','DEFAULT_PEAK_TARIFF_HOURS'),('CONF_SILENT_MODE_WINDOWS','DEFAULT_SILENT_MODE_WINDOWS'),('CONF_GRID_FEE_RULES','DEFAULT_GRID_FEE_RULES'),('CONF_ECL110_DISPLACE_SET_TOPIC','""'),('CONF_ECL110_COMMAND_TOPIC','""'),('CONF_ECL110_STATE_TOPIC','""')]:
    s,n=re.subn(rf'(_F\("\w+", {k}, ){re.escape(d)}, ',lambda m:f'{m[1]}_Text({d}), ',s); assert n==1,(k,n)
sub("_F(\"hot_water\", key, '', ","_F(\"hot_water\", key, _Text(''), ")
sub('CONF_COP_MAP, _Suggested(DEFAULT_COP_MAP)','CONF_COP_MAP, _Text(DEFAULT_COP_MAP)')
sub('async def _fault_text_errors(','''def _blank_cleared_text(flat: dict[str, Any], step: str, stored: dict[str, Any]) -> dict[str, Any]:
    """``flat`` with each text the form showed and the submit left out as ``""``.

    Only a row shown both before and after the submit counts: one it reveals was
    never on the form, and one it hides keeps its text for a later re-enable.
    """
    after = _page_rows(step, {**stored, **flat})
    shown = (row.key for row in _page_rows(step, stored) if isinstance(row.default, _Text) and row in after)
    return {**dict.fromkeys((key for key in shown if key not in flat), ""), **flat}


async def _fault_text_errors(''')
sub('''            errors, saved = await _SAVES[step_id](self, step_id, _flatten_section_input(user_input), current)
''','''            flat = _blank_cleared_text(_flatten_section_input(user_input), step_id, current)
            errors, saved = await _SAVES[step_id](self, step_id, flat, current)
''')
i=s.index('    async def async_step_grid_connection('); j=s.index('    async def _silent_window_errors(')
s=s[:i]+'''    # Main fuse, peak guards and the pump's silent-mode window.
    async_step_grid_connection = _registry_step("grid_connection", lambda _hass, _current: _WINDOW_PLACEHOLDERS)

'''+s[j:]
sub('''    CONF_DHW_WINDOWS: DEFAULT_DHW_WINDOWS,
    CONF_DHW_TANK_VOLUME: DEFAULT_DHW_TANK_VOLUME,
}''','''    CONF_DHW_WINDOWS: (DEFAULT_DHW_WINDOWS, ""),
    CONF_DHW_TANK_VOLUME: (DEFAULT_DHW_TANK_VOLUME,),
}''')
sub('and _same_setting(_DHW_PRESENCE_PAIR_DEFAULTS[key], value))','and any(_same_setting(idle, value) for idle in _DHW_PRESENCE_PAIR_DEFAULTS[key]))')
# payment: one branch for a row that suggests, whatever it suggests
i=s.index('    if default is _STORED:\n        existing = current.get(row.key)'); j=s.index('    value = (\n        default.of(current, hass)')
s=s[:i]+'''    if default is _STORED:
        suggestion = current.get(row.key) or (
            topology.suggest_house_power_entity(None, _house_power_candidates(hass))
            if row.key == CONF_HOUSE_POWER_ENTITY else house_probe_suggestions(current).get(row.key))
        return vol.Optional(row.key, description={"suggested_value": suggestion} if suggestion else None)
    if default is _SUGGESTED:
        return _suggested_optional(current, row.key)
    if isinstance(default, _Suggested):
        return _suggested_optional({row.key: default.fallback, **current}, row.key)
'''+s[j:]
# 3 sections
MOVE={'entities':('indoor','frost',['CONF_FROST_HOLD','CONF_FROST_HOLD_BELOW_C']),
 'entities_metering':('compressor','flow',['CONF_FLOW_METER_ENTITY','CONF_HOUSE_FLOW_METER_ENTITY','CONF_HOUSE_SUPPLY_TEMP_ENTITY','CONF_HOUSE_RETURN_TEMP_ENTITY']),
 'hot_water_tank':('disinfection','heavy_days',['CONF_DHW_QUANTILE_TARGETS_ENABLED'])}
for st,(old,new,ks) in MOVE.items():
    for k in ks:
        s,n=re.subn(rf'(_F\("{st}", {k}, .*)group="{old}"',rf'\1group="{new}"',s); assert n==1,k
open(p,'w').write(s)
import sys; sys.path[:0]=['tests/hastub','.']
from custom_components.heatpump_optimizer import const
NAMES={'frost':'Frost hold','flow':'Water flow meters','heavy_days':'Heavy hot water days'}
for f in ['custom_components/heatpump_optimizer/strings.json',*glob.glob('custom_components/heatpump_optimizer/translations/*.json')]:
    raw=open(f).read(); d=json.loads(raw); steps=d['options']['step']
    for st,(old,new,ks) in MOVE.items():
        sec=steps[st]['sections']; o=sec[old]; n={'name':NAMES[new]}
        for part in ('data','data_description'):
            mv={getattr(const,k):o[part].pop(getattr(const,k)) for k in ks if getattr(const,k) in o.get(part,{})}
            if mv: n[part]=mv
        sec[new]=n
    ascii_=json.dumps(json.loads(raw),indent=2,ensure_ascii=False)==raw.rstrip('\n')
    open(f,'w').write(json.dumps(d,indent=2,ensure_ascii=False)+('\n' if raw.endswith('\n') else ''))
    if not ascii_: print('reformat',f)
