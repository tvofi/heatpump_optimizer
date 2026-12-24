"""Reviewer-built, round 4, on the finder's m7lib and rv_open_seams' plant anchor (real package copy).
json.dumps(obj, default=f): one call, the callable a keyword, the hub the positional before it."""
import sys
g=sys.argv[1]; sys.argv[1]="hub"
import rv_open_seams as R, m7lib as L
arms={"control_kwargs":f"import threading\nthreading.Thread(target=_m7_bump, kwargs={{'cfg': {R.CF}}}).start()",
"json_dumps_default":f"import json\njson.dumps({R.CF}, default=_m7_bump)",
"json_dumps_default_obj_kw":f"import json\njson.dumps(obj={R.CF}, default=_m7_bump)"}
L.run("hub_solve_writes",{g:R.hub(arms[g])})
