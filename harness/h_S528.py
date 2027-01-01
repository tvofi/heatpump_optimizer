from custom_components.heatpump_optimizer import valve_store
import guard_pins,inspect,warnings
warnings.simplefilter("ignore")
names=[n for n,f in inspect.getmembers(guard_pins,inspect.isfunction) if "_stores_backing" in (inspect.getsource(f) if f.__module__=="guard_pins" else "")]
for n in names:
    try: r=getattr(guard_pins,n)()
    except Exception as e: print(n,type(e).__name__,str(e)[:100]); continue
    print(n,{k:bool(v) for k,v in r.items() if "backing" in k or "wood" in k} if isinstance(r,dict) else r)
