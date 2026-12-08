"""Hand mutants of the round-2 block, judged by self_test_reads (the named cases)."""
import sys
from pathlib import Path

SEAT = Path("tools/audit/seat")
sys.path.insert(0, str(SEAT))
import churn_guard_selftest as st  # noqa: E402

orig = (SEAT / "churn_guard.py").read_text()
ND = 'NO_DRIVER = ("unspecified", "unset", "set", "text", "binary", "")'
M = {
    "nodriver_set": (ND, 'NO_DRIVER = ("unspecified", "unset", "text", "binary", "")'),
    "nodriver_text": (ND, 'NO_DRIVER = ("unspecified", "unset", "set", "binary", "")'),
    "nodriver_binary": (ND, 'NO_DRIVER = ("unspecified", "unset", "set", "text", "")'),
    "nodriver_unset": (ND, 'NO_DRIVER = ("unspecified", "set", "text", "binary", "")'),
    "nodriver_unspecified": (ND, 'NO_DRIVER = ("unset", "set", "text", "binary", "")'),
    "nodriver_empty": (ND, 'NO_DRIVER = ("unspecified", "unset", "set", "text", "binary")'),
    "attr_rc": (
        'attr[path] = rc == 0 and o.rstrip("\\r\\n")',
        'attr[path] = o.rstrip("\\r\\n")',
    ),
    "attr_strip_revert": ('o.rstrip("\\r\\n").rsplit', "o.strip().rsplit"),
    "attr_rstrip_all": ('o.rstrip("\\r\\n").rsplit', "o.rstrip().rsplit"),
    "pages_per_page": (
        'f"{path}per_page=100&page={page}"',
        'f"{path}per_page=50&page={page}"',
    ),
    "pages_per_page_101": (
        'f"{path}per_page=100&page={page}"',
        'f"{path}per_page=101&page={page}"',
    ),
    "pages_le": (
        "        if len(got) < 100:\n            return items",
        "        if len(got) <= 100:\n            return items",
    ),
    "pages_stop_99": ("if len(got) < 100:", "if len(got) < 99:"),
    "pages_stop_101": ("if len(got) < 100:", "if len(got) < 101:"),
}
out = Path("ev/copies")
out.mkdir(exist_ok=True)
for k, (a, b) in M.items():
    n = orig.count(a)
    if n != 1:
        print(f"{k}: SITE-NOT-UNIQUE ({n})", flush=True)
        continue
    p = out / f"{k}.py"
    p.write_text(orig.replace(a, b, 1))
    cg = st.load(p, "cg_" + k)
    res = st.self_test_reads(cg)
    fails = [name for name, ok in res.items() if not ok]
    print(f"{k}: {'KILLED' if fails else 'SURVIVED'} {fails}", flush=True)
