from cases_18h import CASES as A
from cases4 import CASES as B
CASES = {**A, **{k+"_nd": v for k, v in {**B, **A}.items()}}
from cases2 import CASES as D
CASES["long_uni_nd"]=D["long_uni"]
CASES["uni500_3kw_m10_nd"]=D["uni500_3kw_m10"]
from cases import CASES as E0
CASES["night_return_nd"]=E0["night_return"]
CASES.update({k[:-3]+"_ep": v for k, v in list(CASES.items()) if k.endswith("_nd")})
