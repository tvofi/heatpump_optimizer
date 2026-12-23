# reviewer: capture the six coordinator goldens in this tree and compare the state strings with the committed fixtures
import golden,json
for n,c in golden.coordinator_scenarios().items():
    fx=json.load(open(f"tests/golden/{n}.json"))["sensors"]
    try: got=golden._jsonable(golden.capture_coordinator(c))["sensors"]
    except Exception as e: print(n,"RAISED",type(e).__name__,str(e)[:160]); continue
    moved=[(k,v.get("native_value"),got[k].get("native_value")) for k,v in fx.items() if isinstance(v,dict) and v.get("native_value")!=got[k].get("native_value")]
    print(n,"moved strings/values:",moved[:6])
