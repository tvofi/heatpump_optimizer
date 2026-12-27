"""posted_verdicts.py <clone> <since ISO>: write refs/remotes/bench/review/posted in <clone>, one commit per
`Fix review:` issue comment since <since>, subject and date as the bus writes them (`verdict: #N <line>`), the date
being the comment's. merge_throughput.py `flow --remote bench` then reads verdicts whose review/ refs origin no longer
holds. About one GET per 100 comments; writes nothing outside <clone>, which should be a scratch one."""
import json
import subprocess
import sys
from datetime import datetime

clone, since = sys.argv[1:3]
JQ = '.[]|{pr:(.issue_url|split("/")|last),at:.created_at,line:(.body|split("\\n")[0])}'
said, page = [], 1
while True:
    out = subprocess.run(["gh", "api", f"repos/tvofi/heatpump_optimizer/issues/comments?since={since}&sort=created"
                          f"&direction=asc&per_page=100&page={page}", "--jq", JQ], capture_output=True, text=True, check=True).stdout
    got = [json.loads(ln) for ln in out.splitlines()]
    said += [c for c in got if c["line"].startswith("Fix review:")]
    if len(got) < 100:
        break
    page += 1
stream = b""
for c in sorted(said, key=lambda c: c["at"]):
    msg = f"verdict: #{c['pr']} {c['line'].strip()}".encode()
    stream += b"commit refs/remotes/bench/review/posted\ncommitter bench <bench@invalid> %d +0000\ndata %d\n%s\n" % (
        datetime.fromisoformat(c["at"].replace("Z", "+00:00")).timestamp(), len(msg), msg)
subprocess.run(["git", "-C", clone, "fast-import", "--quiet", "--force"], input=stream, check=True)
print(f"RESULT posted_verdicts={len(said)}")
