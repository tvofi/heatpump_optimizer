"""The page may not stop a home: a frontend that raises is a warning, and a house without the page never reaches the frontend."""
import sys, types, logging
R=sys.argv[1]; sys.path[:0]=[R+"/tests",R+"/tests/hastub",R+"/custom_components"]
import homeassistant.components as comps
from heatpump_optimizer import frontend as f, const as c
calls=[]
class Raises(types.ModuleType):
    def __getattr__(self, name):
        if name.startswith("__"): raise AttributeError(name)
        def go(*a, **k): calls.append(name); raise TypeError("an argument a later Home Assistant no longer takes")
        return go
sys.modules["homeassistant.components.frontend"]=comps.frontend=Raises("homeassistant.components.frontend")
home=lambda ticked: types.SimpleNamespace(data={}, options={c.CONF_CARD_PAGE: ticked}, title="Villa", entry_id="e1", disabled_by=None)
def hass(homes): return types.SimpleNamespace(data={f._FLAG: "/x.js"}, config_entries=types.SimpleNamespace(async_entries=lambda *a, **k: homes))
f.er=types.SimpleNamespace(async_get=lambda h: types.SimpleNamespace(async_get_entity_id=lambda *a: None))
logging.disable(logging.CRITICAL)
f.show_page(hass([home(False)])); print("no home with the page: frontend calls", calls)
f.show_page(hass([home(True)])); print("a home with the page, frontend raises: frontend calls", calls, "and show_page returned")
h=hass([]); h.data[f._PAGE]=True; f.show_page(h); print("the last home left, frontend raises: frontend calls", calls, "and show_page returned")
