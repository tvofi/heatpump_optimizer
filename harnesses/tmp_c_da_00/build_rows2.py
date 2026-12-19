"""Rewrite rows_c_da_00.tsv: replace every existence-only row (FIELD/STEP/ERR) with its behaviour trace
(trace.py, by todo index), classified strong/weak by strength.py; weak or untraced -> unverifiable;
advice/physics sentences with no code-decidable fact -> no-claim."""
import json, sys
T = "/tmp/claude-0/-home-user-heatpump-optimizer/ed959517-1161-575d-9126-fa658abe91b9/scratchpad/tmp_c_da_00"
sys.path.insert(0, T)
from strength import strong
todo = json.load(open(f"{T}/todo.json"))
tr = {int(l.split("\t")[0]): l.rstrip("\n").split("\t") for l in open(f"{T}/trace.out")}
UPGRADE = {0, 7, 8, 9, 69, 70, 486, 114, 115, 133, 144, 145, 158, 159, 216, 217, 248, 249, 280, 281, 411, 426, 596, 598,
           499, 500, 556, 557, 562, 529, 530, 386, 583, 584, 585, 473}
NOCLAIM = {2, 19, 23, 26, 30, 38, 50, 51, 86, 318, 401, 450, 451, 462, 482, 525, 526, 527, 593}
PRIVACY = {184, 187, 189, 190, 538}
row_of = {}
for i, (k, key, en, ns) in enumerate(todo):
    for n in ns:
        row_of[n] = i
CMD = f"PYTHONPATH=tests/hastub python3 {T}/trace.py "
rows = [l.rstrip("\n").split("\t") for l in open(f"{T}/rows_v1_backup.tsv", encoding="utf-8")]
stats = {}
for n, r in enumerate(rows):
    if n not in row_of:
        continue
    i = row_of[n]
    if i in NOCLAIM:
        rows[n] = [r[0], r[1], "no-claim", "", "", "-", ""]
    elif i in tr and tr[i][2] == "true" and (strong(tr[i][1]) or i in UPGRADE):
        rows[n] = [r[0], r[1], "claim", CMD + str(i), tr[i][1].replace("\t", " ")[:300], "true", ""]
    elif i in tr and tr[i][2] == "false":
        rows[n] = [r[0], r[1], "claim", CMD + str(i), tr[i][1].replace("\t", " ")[:300], "false", "see cand_c_da_00.jsonl"]
    elif i in tr and tr[i][2] == "true":
        rows[n] = [r[0], r[1], "claim", CMD + str(i), tr[i][1].replace("\t", " ")[:300], "unverifiable",
                   "deciding module located only (identifier present); behaviour not traced: time"]
    else:
        rows[n] = [r[0], r[1], "claim", r[3], r[4], "unverifiable", "existence-only check; behaviour not traced: time"]
for r in rows:
    stats[r[5]] = stats.get(r[5], 0) + 1
with open(f"{T}/../ledger/rows_c_da_00.tsv", "w", encoding="utf-8") as f:
    for r in rows:
        f.write("\t".join(c.replace("\t", " ").replace("\n", " ") for c in r) + "\n")
print(len(rows), stats)
