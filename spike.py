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
sub('''    """Suggest the stored value, falling back to ``fallback`` when unset."""

    fallback: Any
''','''    """Suggest the stored value, falling back to ``fallback`` when unset.

    ``emptied`` is what a save stores for a field the user emptied: ``""`` for a
    text, ``None`` for a number; at ``_STORED`` the stored value stands."""

    fallback: Any
    emptied: Any = _STORED


#: Suggest the stored value and render nothing when the key is absent, never a
#: default: ``two_zone_enabled`` and ``dhw_enabled`` are inferred from whether
#: their keys exist, so one written on an untouched save would flip the entry.
_SUGGESTED: Final = _Suggested(None)
#: The same for a number the user can empty.
_OPTIONAL_NUMBER: Final = _Suggested(None, None)
''')
i=s.index('#: Suggest the stored value without defaulting it'); j=s.index('#: The row is a whole field block'); s=s[:i]+s[j:]
sub('''    if isinstance(row.default, _Suggested):
        return row.default.fallback
''','''    if isinstance(row.default, _Suggested):
        return _STORED if row.default.fallback is None else row.default.fallback
''')
i=s.index('def _room_source_fields('); j=s.index('_WATER_LIMIT_C: Final')
s=s[:i]+s[i:j].replace(', _SUGGESTED, ',', _OPTIONAL_NUMBER, ')+s[j:]
for k in ('CONF_WOOD_PRICE_SEK_M3','CONF_HYBRID_SOURCE_COST'): sub(f'_F("building", {k}, _SUGGESTED,',f'_F("building", {k}, _OPTIONAL_NUMBER,')
for k,d in [('CONF_DHW_WINDOWS','DEFAULT_DHW_WINDOWS'),('CONF_HOLIDAY_DHW_WINDOWS',"''"),('CONF_PEAK_TARIFF_MONTHS','DEFAULT_PEAK_TARIFF_MONTHS'),('CONF_PEAK_TARIFF_HOURS','DEFAULT_PEAK_TARIFF_HOURS'),('CONF_SILENT_MODE_WINDOWS','DEFAULT_SILENT_MODE_WINDOWS'),('CONF_GRID_FEE_RULES','DEFAULT_GRID_FEE_RULES'),('CONF_ECL110_DISPLACE_SET_TOPIC','""'),('CONF_ECL110_COMMAND_TOPIC','""'),('CONF_ECL110_STATE_TOPIC','""')]:
    s,n=re.subn(rf'(_F\("\w+", {k}, ){re.escape(d)}, ',lambda m:f'{m[1]}_Suggested({d}, ""), ',s); assert n==1,(k,n)
sub("_F(\"hot_water\", key, '', ","_F(\"hot_water\", key, _Suggested('', ''), ")
sub('CONF_COP_MAP, _Suggested(DEFAULT_COP_MAP)','CONF_COP_MAP, _Suggested(DEFAULT_COP_MAP, "")')
sub('async def _fault_text_errors(','''def _store_emptied(
    flat: dict[str, Any], step: str, stored: dict[str, Any], rendered: dict[str, Any]
) -> dict[str, Any]:
    """``flat`` with each field the user emptied at the value its row declares.

    Emptied: it had a value, the last form, drawn from ``rendered``, held it,
    and this submit still shows its row.
    """
    held = {row.key for row in _page_rows(step, rendered)}
    return {**{row.key: row.default.emptied for row in _page_rows(step, {**stored, **flat})
               if row.key in held and isinstance(row.default, _Suggested)
               and row.default.emptied not in (_STORED, stored.get(row.key, row.default.fallback))}, **flat}


async def _fault_text_errors(''')
sub('''            errors, saved = await _SAVES[step_id](self, step_id, _flatten_section_input(user_input), current)
''','''            flat = _store_emptied(_flatten_section_input(user_input), step_id, current, self._rendered.get(step_id, current))
            errors, saved = await _SAVES[step_id](self, step_id, flat, current)
''')
sub('''            current = {**current, **saved}
        return self.async_show_form(
            step_id=step_id,
            errors=errors,''','''            current = {**current, **saved}
        self._rendered = {**self._rendered, step_id: current}
        return self.async_show_form(
            step_id=step_id,
            errors=errors,''')
sub('''    async def _page(
        self, step_id''','''    #: What each page's last form was drawn from: after a refusal, not the stored config.
    _rendered: Mapping[str, dict[str, Any]] = {}

    async def _page(
        self, step_id''')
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
        return _suggested_optional({}, row.key, current.get(row.key) or (
            topology.suggest_house_power_entity(None, _house_power_candidates(hass))
            if row.key == CONF_HOUSE_POWER_ENTITY else house_probe_suggestions(current).get(row.key)) or None)
    if isinstance(default, _Suggested):
        return _suggested_optional(current, row.key, default.fallback)
'''+s[j:]
sub('def _suggested_optional(current: dict[str, Any], key: str) -> Any:','def _suggested_optional(current: dict[str, Any], key: str, fallback: Any = None) -> Any:')
i=s.index('    """An optional key that suggests the stored value, never'); j=s.index('    if key in current:\n        return vol.Optional(key, desc')
s=s[:i]+'''    """An optional key that suggests the stored value, else ``fallback``.

    Never a ``default``: voluptuous refills one for a key the submission left
    absent, so an emptied field would come back. #1258: the Configure quick
    setup shows an entry's wood probes, not pickers that read as unconfigured.
    """
'''+s[j:]
sub('''    if key in current:
        return vol.Optional(key, description={"suggested_value": current[key]})
    return vol.Optional(key)
''','''    shown = current.get(key, fallback)
    return vol.Optional(key, description=None if shown is None else {"suggested_value": shown})
''')
sub('dhw_spec_problem(submit[CONF_SILENT_MODE_WINDOWS])','dhw_spec_problem(submit.get(CONF_SILENT_MODE_WINDOWS) or "")')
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
