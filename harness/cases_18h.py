"""The review's long_uni with room before the return for the whole estimate (its own run begins 14 h before it, the estimate asks 14.6 h)."""
from cases2 import CASES as _R
CASES = {"long_uni_18h": {**_R["long_uni"], "lead": 18.0}}
