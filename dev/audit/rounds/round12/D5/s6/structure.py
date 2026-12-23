"""D5-s6 M1/M2/M4-C2: the outline universe of the seven files, and mechanical resolution of what their comment units name.

Metric: `document`/`heading`/`link` rows `text_ledger.py outline` prints for the seven files (M1, M2 universe);
        repository paths and `file.py:symbol` citations in the 578 comment units that resolve to nothing (C2);
        internal reader targets: a flag a module docstring's usage lines show that the module never reads (M1's dead end).
Key: the path or flag string the unit's text carries, resolved against the tree under test and the module source.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s6/structure.py [--plant]
      (--plant adds one unit naming a missing path and one usage flag nobody reads: both counts rise by one)
Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce; exact counts; linux x86_64, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import re, subprocess, sys, time
from pathlib import Path
import run_ledger as R

PATHRE = re.compile(r"(?<![\w./*<>{}$-])((?:[\w.-]+/)*[\w-]+\.(?:py|sh|mjs|js|json|md|mdc|yml|yaml|txt|html|tsv))\b(?!\*)")


def main():
    t0 = time.process_time(), time.thread_time()
    out = subprocess.run([sys.executable, "tools/audit/text_ledger.py", "outline", "--root", ".", *R.FILES],
                         capture_output=True, text=True, check=True).stdout.splitlines()
    print(f"RESULT outline_rows={len(out)} rows")
    units = R.load_units()
    if "--plant" in sys.argv:
        units.append((R.FILES[0], "planted", 0, "comment", "# see tools/audit/no_such_file.py"))
        units.append((R.FILES[0], "planted2", 2, "docstring", "python3 tools/audit/carry_audit.py --no-such-flag"))
    tree = {str(p.relative_to(R.ROOT)) for p in R.ROOT.rglob("*") if p.is_file() and "round12" not in p.parts}
    names = {Path(p).name for p in tree}
    cited, missing, flags, unread = 0, [], 0, []
    for f, u, ln, kind, text in units:
        for m in PATHRE.findall(text):
            cited += 1
            if m not in tree and (("/" in m and not any(t.endswith("/" + m) for t in tree)) or ("/" not in m and m not in names)):
                missing.append((u, ln, m))
        if kind == "docstring" and ln <= 3:
            src = (R.ROOT / f).read_text().replace(text, "")
            for fl in sorted(set(re.findall(r"(?<![\w-])--[a-z][\w-]+", text))):
                flags += 1
                if f'"{fl}"' not in src and f"'{fl}'" not in src:
                    unread.append((u, ln, fl))
    for r in missing: print("MISSING", *r)
    for r in unread: print("UNREAD-FLAG", *r)
    print(f"RESULT paths_cited={cited} citations"); print(f"RESULT paths_unresolved={len(missing)} citations")
    print(f"RESULT usage_flags={flags} flags"); print(f"RESULT usage_flags_unread={len(unread)} flags")
    p, t = time.process_time() - t0[0], time.thread_time() - t0[1]
    print(f"RESULT thread_factor={p / max(t, 1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT swapins={dict(l.split() for l in open('/proc/vmstat')).get('pswpin')}")


main()
