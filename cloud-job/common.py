import sys, os, json, pathlib
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v,"1")
sys.dont_write_bytecode=True
ROOT=pathlib.Path(__file__).resolve().parent/"tree"
if not ROOT.exists(): ROOT=pathlib.Path(os.environ["HPO_TREE"])
sys.path[:0]=[str(ROOT/"tests/hastub"),str(ROOT/"tests"),str(ROOT/"custom_components")]
from harness import FakeEntry, FakeHass
from heatpump_optimizer import assistant, assistant_flow, config_flow, const as c, settings_index, quick_setup
STR=json.load(open(ROOT/"custom_components/heatpump_optimizer/strings.json"))
def catalogue(section="options"):
    flat={}
    def walk(n,p):
        for k,v in n.items():
            walk(v,p+k+".") if isinstance(v,dict) else flat.__setitem__(p+k,v)
    walk(STR[section],f"component.{c.DOMAIN}.{section}.")
    return flat
def catalog_for(cfg,hass=None):
    hass=hass or FakeHass()
    e=settings_index.index(config_flow._OPTION_PAGES,config_flow._page_schema,catalogue(),cfg,hass,[dict(cfg)])
    return assistant.build_catalog(e,config_flow._OPTION_FIELDS,cfg,assistant_flow.page_gates(),assistant.build_row_gates()), e
def brief_for(cfg,sections):
    cat,_=catalog_for(cfg)
    b=assistant.build_tuning_brief(cat,cfg,assistant_flow.shape_tuple,tuple(config_flow._FLOW_OPTIONAL_ENTITY_KEYS),sections,registry_rows=config_flow._OPTION_FIELDS)
    return cat,b
def size(o): return len(json.dumps(o,ensure_ascii=False,separators=(",",":")).encode())
