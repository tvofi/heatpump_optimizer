"""What the diagnostics download holds of a press: the wish, and no trace of when it was pressed."""
import asyncio, json, sys
sys.path[:0]=["tests","custom_components","tests/hastub","dev/audit/rounds/round13/D17/s3"]
import logging; logging.disable(logging.CRITICAL)
from rig import *
from heatpump_optimizer import diagnostics, thermostat, debugger, boost
async def main():
    fresh(); r=Rig({"comfort_temp_day":21.,"comfort_temp_night":19.5,"min_temperature":18.,"max_temperature":25.}); await r.start()
    r.now=r.now.replace(hour=21,minute=33,second=17); r.touch()
    await thermostat.press(r.c, True, "house"); 
    doc=json.loads(storage._DISK[next(k for k in storage._DISK if k.endswith('boost'))]) if isinstance(storage._DISK[next(k for k in storage._DISK if k.endswith('boost'))],str) else storage._DISK[next(k for k in storage._DISK if k.endswith('boost'))]
    print('stored', doc)
    entry=r.entry
    got=diagnostics.redacted({"debug":{"stores":{"x_boost":doc}}},[])
    print('in the debug bundle', got)
    r.now=r.now.replace(hour=23,minute=50); r.touch(); await r.cycle(1)
    d=json.dumps(await diagnostics.async_get_config_entry_diagnostics(r.hass,entry),default=str)
    for w in ('feel_days','21:33','19:33','23:33','739630','23:45','"room"'): print('download holds',w,':',w in d)
asyncio.run(main())
