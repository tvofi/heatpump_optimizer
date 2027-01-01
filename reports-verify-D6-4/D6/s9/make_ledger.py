"""D6-s9: writes LEDGER.tsv, one row per unit, from the seat's judged rows (verdicts.tsv). Command (export root):
python3 dev/audit/rounds/round13/D6/s9/make_ledger.py UNITS.txt   (UNITS = text_ledger.py units --dim D6 --seat D6-s9 output)
A row's result is the deciding line as it stands in the tree, read at build time; RESULT lines count the verdicts."""
import csv, re, sys
from collections import Counter
from pathlib import Path
H = Path(__file__).resolve().parent; C = "custom_components/heatpump_optimizer/"
V = {r[0]: r[1:] for r in (l.rstrip("\n").split("\t") for l in (H / "verdicts.tsv").read_text().splitlines())}
out, n = ["unit\tline\tkind\tcommand\tresult\tverdict\ttruth"], Counter()
clean = lambda s: " ".join(s.replace("\t", " ").split())
for l in Path(sys.argv[1]).read_text().splitlines():
    u, line = l.split("\t")[:2]
    verdict, ref, quote, note = V[u]
    f = u.split("#")[0]
    if verdict == "-":
        out.append(f"{u}\t{line}\tno-claim\t-\t-\t-\t-"); n[f, "no-claim"] += 1; continue
    m = re.match(r"([\w./-]+?)(?::(\d+))?$", ref)
    path = next((p for p in ((C + m.group(1), m.group(1)) if m else ()) if Path(p).exists()), None)
    if ref.startswith("probe:"): cmd, res = f"probes.py {ref[6:]}", "CONTRADICTED"
    elif ref.startswith("probe2:"): cmd, res = f"probes2.py {ref[7:]}", "CONTRADICTED"
    elif ref in ("plans.py", "nav.sh", "decide.py", "decide2.py"): cmd, res = ref, note
    elif quote == note and verdict == "true": cmd, res = f"see result; code: {ref}", note
    elif path and m.group(2): 
        L = Path(path).read_text().splitlines(); k = min(int(m.group(2)), len(L)); cmd, res = f"sed -n {k}p {path}", L[k - 1].strip()[:160] or quote
    elif path: cmd, res = f"grep -n . {path}", quote
    else: cmd, res = "none found", quote
    out.append("\t".join((u, line, "claim", cmd, clean(res) or clean(quote) or "-", verdict, clean(note) if verdict != "true" else "-"))); n[f, verdict] += 1
(H / "LEDGER.tsv").write_text("\n".join(out) + "\n")
for k, c in sorted(n.items()): print(f"RESULT {k[0].split('/')[-1]}.{k[1]}={c} count")
