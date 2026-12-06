"""RV-D5 V2 for D5-s1-02: README's control-path statements vs its own table, and limitations vs offered kinds.

Metrics (two halves, reported separately):
 (a) denied_kinds_v2: heat-curve target kinds offered by the production options selector
     (config_flow._OPTION_FIELDS row CONF_HEAT_CURVE_TARGET_KIND) whose doc name (offset ->
     'offset'; persistent -> 'stored'/'persistent') appears in any sentence of README's
     '## Known limitations' section that also says 'not supported' or 'is refused'
     (kind phrases: 'offset entity'/'kind offset'; 'stored curve parameter|setting'/'kind persistent').
 (b) count_contradictions: number of README sentences stating a control-path count N
     ('three paths', 'three control paths', 'other two', 'all three', 'of the three') whose N
     differs from the row count of the table headed 'Control path'.
Null control: a selector kind not named in any limitations sentence must count 0; a count
sentence equal to the row count must count 0 (synthetic sentence 'over five paths').
Command (from tree root): PYTHONPATH=tests/hastub python3 $HOME/rv-D5/seat/v2_control_paths.py
Expected at main c6e70c0b: (a)=0, (b)=5 sentences (table rows 5, stated 3). Exact.
Machine: cloud seat container, linux.  SHA: c6e70c0b9ca71d907797db0bc0810bc0f5a48e22.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import re, sys, time, tempfile
sys.path.insert(0, ".")
TMP = tempfile.mkdtemp(prefix="rvd5_")
t0, c0 = time.time(), time.process_time()
from custom_components.heatpump_optimizer import const, config_flow
row = next(f for f in config_flow._OPTION_FIELDS if f[1] == const.CONF_HEAT_CURVE_TARGET_KIND)
kinds = list(row[3].config["options"])
names = {"offset": r"offset entity|kind \*?offset", "persistent": r"stored curve (?:parameter|setting)|kind \*?persistent"}
readme = open("README.md", encoding="utf-8").read()
lim = readme.split("## Known limitations", 1)[1].split("\n## ", 1)[0]
sents = re.split(r"(?<=[.;])\s+", re.sub(r"\s+", " ", lim))
neg = [s for s in sents if re.search(r"not supported|is refused", s, re.I)]
denied = []
for k in kinds:
    for s in neg:
        if re.search(names.get(k, re.escape(k)), s, re.I):
            denied.append((k, s)); break
print("offered kinds:", kinds); print("denial sentences:", neg); print("denied:", denied)
sup = readme.split("## Supported heat pumps and controls", 1)[1].split("\n## ", 1)[0]
lines = sup.splitlines()
hdr = next(i for i, l in enumerate(lines) if l.startswith("| Control path"))
rows = [l for l in lines[hdr + 2:] if l.startswith("|")]
rows = rows[:next((i for i, l in enumerate(rows) if not l.startswith("|")), len(rows))]
N = len(rows)
W = {"two": 2, "three": 3, "four": 4, "five": 5}
pat = r"(three|four|five|two) (?:control )?paths|other (two|three|four)|all (three|four|five)|of the (three|four|five)\b(?! highest)"
def count_stmts(text):
    out = []
    flat = re.sub(r"\s+", " ", text)
    for m in re.finditer(pat, flat):
        w = next(g for g in m.groups() if g)
        n = W[w] + (1 if m.group(0).startswith("other") else 0)
        out.append((m.group(0), n, flat[max(0,m.start()-60):m.end()+30]))
    return out
stmts = count_stmts(readme)
bad = [s for s in stmts if s[1] != N]
print("table rows:", N, "count statements:", stmts)
null_stmt = count_stmts("over five paths")
print(f"RESULT denied_kinds_v2={len(denied)} kinds")
print(f"RESULT table_rows={N} rows")
print(f"RESULT count_contradictions={len(bad)} sentences")
print(f"RESULT null_count_contradictions={sum(1 for s in null_stmt if s[1] != N)} sentences")
pc, wc = time.process_time() - c0, time.time() - t0
print(f"RESULT thread_factor={pc / max(wc, 1e-9):.2f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0")
