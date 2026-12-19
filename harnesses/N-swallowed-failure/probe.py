#!/usr/bin/env python3
"""Probe for N-swallowed-failure: drive store.load_mapping with a store whose
async_load raises OSError on every call; count records at WARNING+ emitted by
the package logger.  instance => RESULT warning_records=0 with returned=None.
Run (from tree root): PYTHONPATH=tests/hastub python3 <abs>/probe.py
"""
import asyncio, logging, sys
sys.path.insert(0, "custom_components")
from heatpump_optimizer import store  # noqa: E402

class H(logging.Handler):
    def __init__(self):
        super().__init__(logging.DEBUG); self.recs = []
    def emit(self, r): self.recs.append(r)

class Bad:
    key = "heatpump_optimizer.boost"
    async def async_load(self):
        raise OSError("disk I/O error")

h = H(); lg = logging.getLogger("custom_components.heatpump_optimizer"); lg.addHandler(h); lg.setLevel(logging.DEBUG)
logging.getLogger("heatpump_optimizer").addHandler(h); logging.getLogger("heatpump_optimizer").setLevel(logging.DEBUG)
outs = [asyncio.run(store.load_mapping(Bad(), "boost state")) for _ in range(5)]
print("RESULT calls=5 returned_none=%d" % sum(o is None for o in outs))
print("RESULT warning_records=%d" % sum(r.levelno >= logging.WARNING for r in h.recs))
print("RESULT debug_records=%d" % sum(r.levelno == logging.DEBUG for r in h.recs))
