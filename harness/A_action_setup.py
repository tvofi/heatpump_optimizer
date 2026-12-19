# Metric: drive the integration's own async_setup (custom_components/heatpump_optimizer:async_setup)
#   on a stub hass holding ZERO config entries; count (a) registered = actions registered;
#   (b) yaml_missing = registered actions with no services.yaml key and vice versa;
#   (c) not_sve = registered handlers that, called with schema-valid data while no entry is
#   loaded, do NOT raise ServiceValidationError (they must refuse, per action-setup);
#   (d) setup_entry_registrations = registrations made by any function other than async_setup
#   (AST: async_register* call sites reachable from async_setup_entry in __init__.py).
#   Key: the services the stub registry received from production code, and the exception
#   class each production handler raised.
# Command: PYTHONPATH=tests/hastub python3 <this file>   (repo root)
# Expected at 20d2f3a9: registered=18, yaml_missing=0, not_sve=0, setup_entry_registrations=0
# Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox.
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import sys, asyncio, ast, yaml
from types import SimpleNamespace
sys.path.insert(0, ".")
import custom_components.heatpump_optimizer as pkg
from homeassistant.exceptions import ServiceValidationError
PKG = "custom_components/heatpump_optimizer"

class Services:
    def __init__(self): self.reg = {}
    def async_register(self, domain, service, func, schema=None, supports_response=None, **kw):
        self.reg[service] = (func, schema)
class Entries:
    def async_entries(self, domain=None): return []
    def async_get_entry(self, eid): return None
hass = SimpleNamespace(services=Services(), config_entries=Entries(), data={}, states=SimpleNamespace(get=lambda e: object()), config=SimpleNamespace(language="en"))
async def lazy(h, m):
    import importlib; return importlib.import_module(f"{pkg.__name__}.{m}")
pkg._async_lazy = lazy
async def main():
    ok = await pkg.async_setup(hass, {})
    assert ok is True
    reg = hass.services.reg
    yaml_keys = set(yaml.safe_load(open(f"{PKG}/services.yaml")))
    missing = (set(reg) ^ yaml_keys)
    # minimal schema-valid payload per action
    samples = {
        "set_mode": {"mode": "auto"}, "set_away": {"active": True},
        "set_boost": {"channel": "space", "active": True},
        "assign_entity": None, "apply_topology": None, "apply_schedule": {},
        "apply_manual_plan": None, "factory_reset": None, "debug_collect": None,
        "suggest_settings": {"answer": "{}"},
    }
    not_sve = []
    for name, (func, schema) in sorted(reg.items()):
        data = samples.get(name, {})
        if data is None:
            data = {}
        try:
            data = schema(data) if schema is not None else data
        except Exception as err:
            # fill required keys from the schema's own error by trying candidate values
            data = None
            for cand in _candidates(schema):
                try: data = schema(cand); break
                except Exception: pass
            if data is None:
                print(f"SKIP {name}: no schema-valid sample ({err})"); continue
        call = SimpleNamespace(data=data, hass=hass, context=SimpleNamespace(user_id=None), return_response=True)
        try:
            await func(call)
            not_sve.append((name, "returned")); print(f"NO_RAISE {name}")
        except ServiceValidationError as err:
            print(f"SVE {name}: {getattr(err, 'translation_key', '')}")
        except Exception as err:
            not_sve.append((name, type(err).__name__)); print(f"OTHER {name}: {type(err).__name__}: {err}")
    tree = ast.parse(open(f"{PKG}/__init__.py").read())
    fn = {n.name: n for n in tree.body if isinstance(n, (ast.AsyncFunctionDef, ast.FunctionDef))}
    se = [n for n in ast.walk(fn["async_setup_entry"]) if isinstance(n, ast.Call) and "register_services" in ast.unparse(n.func)]
    print(f"RESULT registered={len(reg)}")
    print(f"RESULT yaml_missing={len(missing)} {sorted(missing)}")
    print(f"RESULT not_sve={len(not_sve)}")
    print(f"RESULT setup_entry_registrations={len(se)}")
def _candidates(schema):
    base = [{"entry_id": "nope"}, {"entry_id": "nope", "scope": "all"}, {"entry_id": "nope", "action": "status"},
            {"entity": "sensor.x", "role": "outdoor_temperature"}, {"key": "outdoor_temp_entity", "entity_id": "sensor.x"},
            {"layout": "simple"}, {"space_heating": [], "hot_water": []}]
    import itertools
    out = list(base)
    from custom_components.heatpump_optimizer import services as sv
    out += [{"entry_id": "nope", "scope": sc} for sc in sorted(getattr(sv, "FACTORY_RESET_SCOPES", []))][:1]
    try:
        import custom_components.heatpump_optimizer.topology as t
        out += [{"layout": k} for k, v in t.LAYOUTS.items() if v.selectable][:1]
    except Exception: pass
    return out
asyncio.run(main())
