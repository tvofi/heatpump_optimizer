import json
o=json.load(open("@ROOT@/work/order.json")); print(type(o),len(o)); print(json.dumps(o[:2] if isinstance(o,list) else {k:str(v)[:200] for k,v in o.items()})[:700])
