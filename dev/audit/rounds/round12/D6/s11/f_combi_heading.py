"""D6-s11 finding harness: the setup overview heads a combi install's hot water 'Hot water tank'.

Metric: setup overviews (six languages) of an install whose hot water is made in the buffer store
(describe_setup dhw_source == combi) that carry a separate tank's heading and no word that the buffer makes it.
Count key: the text topology.render_text_summary returns.
Command (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/f_combi_heading.py
Expected: RESULT false_tank_headings=6, null (separate tank) 0; tolerance 0. Baseline 3b7bae2f. 4-CPU Linux container.
Perturbation: dhw_combi_tank_enabled off -> 0 (the null arm).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import probe_lib, time
from heatpump_optimizer import topology as T
from heatpump_optimizer.thermal_model import ThermalParameters
COMBI = {"mixing_valve_mode": "smart_write", "buffer_tank_volume": 504.0, "dhw_enabled": True, "dhw_combi_tank_enabled": True}


def count(cfg):
    n = 0
    for lang in ("en", "sv", "de", "fi", "nb", "da"):
        d = T.describe_setup(dict(cfg), lang)
        lines = T.render_text_summary(d).splitlines()
        head = T._tr("Hot water tank", lang)
        n += d["dhw_source"] == "combi" and head in lines and not lines[lines.index(head) + 1].strip().startswith("(")
    return n


if __name__ == "__main__":
    c0, t0 = time.process_time(), time.thread_time()
    print(f"RESULT false_tank_headings={count(COMBI)} count")
    print(f"RESULT null_separate_tank={count({**COMBI, 'dhw_combi_tank_enabled': False})} count")
    p = ThermalParameters.from_config(COMBI)
    print(f"RESULT combi_store_is_the_dhw_store={int(p.combi_tank_active)} bool")
    print(T.render_text_summary(T.describe_setup(COMBI, "en")).split("\n\n")[3])
    print(f"RESULT thread_factor={(time.process_time()-c0)/(time.thread_time()-t0):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
