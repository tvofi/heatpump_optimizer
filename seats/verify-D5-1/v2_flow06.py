"""V2 finding 06 (verify-D5-1): the options flow's AI review page submitted as the browser sends an untouched form (every suggested_value filled in).
Metric: options written by that submit that the sentence "leaving the review form unchanged writes nothing" excludes. Null control: every field cleared. Run: PYTHONPATH=tests/hastub:tests python3 <this>"""
import sys,asyncio,json
sys.path[:0]=['tests','custom_components']
from harness import FakeHass,FakeEntry
from heatpump_optimizer import config_flow as cf,const as c,assistant as a
async def go(clear):
    h=FakeHass(); h.states._states={}; e=FakeEntry(data={"tibber_token":"x","weather_entity":"weather.home"},options={c.CONF_PRICE_WEIGHT:1.0}); h.config_entries.entries.append(e)
    f=cf.HeatPumpOptimizerOptionsFlow(e); f.hass=h; await f.async_step_assistant(None)
    r=await f.async_step_assistant({a.ANSWER_FIELD:json.dumps({"format":"hpo-suggest/1","items":[{"key":c.CONF_PRICE_WEIGHT,"value":2.5,"reason":"t"}]})})
    sent={str(getattr(k,'schema',k)):(getattr(k,'description',None) or {}).get('suggested_value') for k in r['data_schema'].schema}; sent={k:v for k,v in sent.items() if v is not None}
    await f.async_step_assistant({} if clear else dict(sent)); return sent,dict(e.options)
s,o=asyncio.run(go(False)); _,n=asyncio.run(go(True))
print('untouched form sends',s); print(f"RESULT settings_written_by_untouched_form={int(o[c.CONF_PRICE_WEIGHT]!=1.0)} price_weight 1.0 -> {o[c.CONF_PRICE_WEIGHT]}"); print(f"RESULT null_cleared_form_writes={int(n[c.CONF_PRICE_WEIGHT]!=1.0)}")
