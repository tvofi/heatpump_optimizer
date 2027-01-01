"""The card's resource registration against this core's own Lovelace data, YAML and storage resources."""
import asyncio, logging, os, sys, types
sys.path.insert(0, os.environ["TREE"])
from homeassistant.const import __version__ as V
from homeassistant.components.lovelace import LovelaceData
from homeassistant.components.lovelace.resources import ResourceYAMLCollection
from custom_components.heatpump_optimizer import frontend
import dataclasses
lines=[]
class K(logging.Handler):
    def emit(self, r): lines.append(f"{r.levelname}: {r.getMessage()[:150]}" + (f"  [{r.exc_info[0].__name__}: {r.exc_info[1]}]" if r.exc_info else ""))
logging.getLogger().addHandler(K()); logging.getLogger().setLevel(logging.INFO)
names=[f.name for f in dataclasses.fields(LovelaceData)]
kw={"dashboards":{},"resources":ResourceYAMLCollection([]),"yaml_dashboards":{}}
kw["mode" if "mode" in names else "resource_mode"]="yaml"
hass=types.SimpleNamespace(data={"lovelace":LovelaceData(**kw)})
asyncio.run(frontend._register_lovelace_resource(hass,"/heatpump_optimizer_static/heatpump-optimizer-card.js?v=1"))
print(V,names); print("  ","\n   ".join(l for l in lines))
import homeassistant.components.http as h
print("   StaticPathConfig:",hasattr(h,"StaticPathConfig"),"| register_static_path:",hasattr(getattr(h,"HomeAssistantHTTP",object),"register_static_path"))
