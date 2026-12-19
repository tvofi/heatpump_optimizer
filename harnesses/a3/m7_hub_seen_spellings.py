"""Non-finding sweep for hub_solve_writes: spellings of an in-place hub write the census SHOULD see.
Each arm adds one write to async_run_optimization; a reading of 1 means seen."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m7lib as L

ANCHOR = '        _LOGGER.info("Running heat pump optimization (predictive MPC)")\n'
KW = '''
def _m7_kw(*, cfg):
    cfg.comfort_weight = 1.0
'''


def plant(call: str, extra: str = ""):
    def apply(root):
        L.edit(root, "coordinator.py", ANCHOR, ANCHOR + call)
        if extra:
            L.append(root, "coordinator.py", extra)
    return apply


arms = {
    "baseline": None,
    "tuple_bind": plant("        cfg, _p = ctx._opt_config, ctx._thermal_params\n        cfg.comfort_weight = 1.0\n"),
    "walrus": plant("        if (cfg := ctx._opt_config) is not None:\n            cfg.comfort_weight = 1.0\n"),
    "ifexp": plant("        cfg = ctx._opt_config if ctx else None\n        cfg.comfort_weight = 1.0\n"),
    "for_tuple_literal": plant("        for cfg in (ctx._opt_config,):\n            cfg.comfort_weight = 1.0\n"),
    "kwonly_param": plant("        _m7_kw(cfg=ctx._opt_config)\n", KW),
    "augassign": plant("        ctx._opt_config.comfort_weight += 1.0\n"),
    "del_attr": plant("        del ctx._opt_config.comfort_weight\n"),
    "dunder_dict_item": plant('        ctx._opt_config.__dict__["comfort_weight"] = 1.0\n'),
}

if __name__ == "__main__":
    res = L.run("hub_solve_writes", arms)
    for k, v in res.items():
        if k != "baseline":
            print(f"{k}: {'seen' if v > res['baseline'] else 'NOT SEEN'}")
