"""red_timing.py <repo> <dispatched-ledger> <cache.json>... : for every red-family block (the verdict
words below), the reviewer's dispatch time (bus ledger row whose nonce the verdict's bus-nonce line
names) against the head's failing check runs (check-runs API). Classes: known-red (a failure had
concluded before the dispatch), in-flight (the first failure concluded after the dispatch),
no-failed-run (no failing check run at the head), unread (no nonce, no ledger row, or no read)."""
import json
import re
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

repo, ledger = sys.argv[1], sys.argv[2]
# The nonce grammar has one owner, review_strength.py; this harness reads it unanchored (the first
# bus-nonce anywhere in the body), which is the reading red-timing.txt was produced with.
sys.path.insert(0, str(Path(repo) / "tools/audit/seat"))
import review_strength  # noqa: E402
NONCE = re.compile(review_strength.NONCE_RE.pattern.removeprefix("^"))
RED = {"ci-red", "introduced-red", "tests-red", "test-red", "red-check", "red-head", "required-red",
       "ci-red-inherited", "code-red", "inherited-red", "self-test-red", "ci-unread"}
# Reds a dispatch is not meant to hold on: main's nightly grade, a raise awaiting the owner, the umbrella.
SKIP = {"tests / nightly-status", "budget-raise-gate / budget-raise-gate", "gate"}
VERD = re.compile(r"^Fix review:\s*blocked\s+([0-9a-f]{7,40})\s+([A-Za-z0-9_-]+)", re.I)
disp = {}
for line in open(ledger):
    p = line.split()
    if len(p) >= 5:
        disp[p[3]] = p[4]
reads = {}
for f in sys.argv[3:]:
    reads.update(json.load(open(f))["prReads"])
items = []
for pr, f in reads.items():
    for c in f.get("comments", []):
        body = (c.get("body") or "").strip()
        m = VERD.match(body.split("\n")[0])
        if not m or m.group(2).lower() not in RED:
            continue
        n = NONCE.search(body)
        items.append((pr, m.group(1), m.group(2).lower(), c["created_at"], n.group(1) if n else None))


def full(h):
    r = subprocess.run(["git", "-C", repo, "rev-parse", "--verify", "--quiet", h + "^{commit}"], capture_output=True, text=True)
    return r.stdout.strip() or h


def one(it):
    pr, head, word, at, nonce = it
    d = disp.get(nonce) if nonce else None
    r = subprocess.run(["gh", "api", "--paginate", "--slurp",
                        f"repos/tvofi/heatpump_optimizer/commits/{full(head)}/check-runs?per_page=100"],
                       capture_output=True, text=True)
    if r.returncode:
        return it, d, "unread", None
    runs = [x for page in json.loads(r.stdout) for x in page.get("check_runs", [])]
    fails = sorted((x["completed_at"], x["name"]) for x in runs
                   if x.get("conclusion") == "failure" and x.get("completed_at") and x["name"] not in SKIP)
    if not d:
        return it, d, "unread-dispatch", fails[0] if fails else None
    if not fails:
        return it, d, "no-failed-run", None
    return it, d, ("known-red" if fails[0][0] < d else "in-flight"), fails[0]


with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(one, items))
tally = Counter()
for (pr, head, word, at, nonce), d, cls, first in res:
    tally[cls] += 1
    print(f"#{pr}\t{head[:10]}\t{word}\tdispatch={d}\tverdict={at}\t{cls}\t{first}")
print("ITEMS", len(items))
for k, v in tally.most_common():
    print("TALLY", k, v)
