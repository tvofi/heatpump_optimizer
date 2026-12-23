import json
D=["config_flow_steps.py","finite_boundary.py","features_surface.py"]
ss="scenario_savings.py"
json.dump([["null",ss,"import math","import math",D],
["4700-coverage-boolop",ss,"eligible_h > 0 and key == open_m","eligible_h > 0 or key == open_m",D],
["4700-coverage-other",ss,"(other_basis or denom <= 0)","(other_basis and denom <= 0)",D]],open("/root/m3.json","w"))
