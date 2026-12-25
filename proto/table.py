"""table.py RESULT.jsonl...: one line per closed-loop run of layered.py."""
import json
import sys

rows = [json.loads(line) for path in sys.argv[1:] for line in open(path)]
for r in sorted(rows, key=lambda r: (r["plant"], r["setup"], r["arm"])):
    print(f"{r['plant']:6}{r['setup']:12}{r['arm']:10} kwh{r['kwh']:6} cost{r['cost']:7} net{r['net']:8} miss{r['miss']:5} "
          f"cold{r['cold']:5} low{r['room_low']:6} room{r['room']:6} top{r['top']} bot{r['low']} st{r['starts']} cpu{r['cpu']} {r['status'][:10]}")
