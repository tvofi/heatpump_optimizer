"""reviews.py MERGES.jsonl REPO OUT.json: sentences of review comments, on merges of rounds 11 and 12, where a reviewer weighs the score."""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
prs = sorted({(r["pr"], r["round"]) for r in map(json.loads, open(sys.argv[1])) if r["round"] >= 11 and r["pr"]}); repo = sys.argv[2]
PAT = re.compile(r"arch(?:itecture)?[ -]?score|archscore|\bdS\b|coord_footprint|duplication_copies|literal_clone_copies|params_over_10", re.I)
HARD = re.compile(r"\bgam(?:e|ing|ed)\b|does not (?:read|see|measure)|contradict|disagree|only moves|no better|reads? (?:worse|WORSENS)|blind|without improving|not an improvement|cannot see|rename|respell|relocat|cosmetic|paid|payment", re.I)
def get(p):
    r = subprocess.run(["gh", "api", f"repos/{repo}/issues/{p[0]}/comments?per_page=100", "--jq", "[.[]|{u:.user.login,b:.body}]"], capture_output=True, text=True)
    return p[0], json.loads(r.stdout) if r.returncode == 0 else None
with ThreadPoolExecutor(6) as ex: got = dict(ex.map(get, prs))
rows = [{"pr": p, "text": ln.strip()[:600]} for p, cs in got.items() for c in cs or [] for ln in c["b"].splitlines() if PAT.search(ln) and HARD.search(ln)]
json.dump({"prs": len(prs), "unread": [p for p, c in got.items() if c is None], "rows": rows}, open(sys.argv[3], "w"), indent=1)
print(len(prs), "PRs", sum(c is None for c in got.values()), "unread", len(rows), "lines")
for r in rows: print(r["pr"], r["text"][:330])
