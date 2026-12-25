"""Extra mutants of the reviewer's own, in private copies: does each check read production, or its own copy?"""
import os,sys,pathlib,subprocess
sys.argv=["x"]; sys.path.insert(0,os.environ["HARNESS_DIR"]); import mut
from concurrent.futures import ThreadPoolExecutor
d0="custom_components/heatpump_optimizer/"
C=[("model",d0+"dhw_learning.py","-np.log(end_delta / start_delta) / dt_h","(1.0 - end_delta / start_delta) / dt_h"),
("model",d0+"const.py","DHW_COOLING_REFERENCE_DELTA: Final = ","DHW_COOLING_REFERENCE_DELTA: Final = 1.5 * "),
("model",d0+"dhw_learning.py","else DHW_COOLING_ALPHA_UP","else DHW_COOLING_ALPHA_DOWN"),
("model",d0+"dhw_learning.py","DHW_COOLING_ALPHA_UP = 0.02","DHW_COOLING_ALPHA_UP = 0.04"),
("surface",d0+"modbus_prefill.py","_DAY_BITS = 0b11111110","_DAY_BITS = 0b11111111"),
("surface",d0+"modbus_prefill.py","_DAY_BITS = 0b11111110","_DAY_BITS = 0b01111110"),
("model",d0+"dhw_learning.py","temp_drop / dt_h - self.standby.at(previous_temp)\n        if","temp_drop / dt_h\n        if")]
def go(a):
    k,(s,f,o,n)=a; d=mut.clone(k); p=d/f; t=p.read_text(); assert o in t,o; p.write_text(t.replace(o,n,1))
    try: r=mut.run(d,f"tests/features_{s}.py")
    finally: p.write_text(t)
    return f"{n[:60]!r}: before={len(r['before'])} section={[x.split('  [')[0][:90] for x in r['sec']]} end={r['end']}"
import queue
with ThreadPoolExecutor(2) as ex:
    for i in range(0,len(C),2):
        for l in ex.map(go,[(j,c) for j,c in enumerate(C[i:i+2])]): print(l)
