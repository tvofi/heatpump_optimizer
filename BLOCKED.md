Question: R11-CI-RATE-BUDGET's after-edge, PR 4127 (R11-CHURN-GUARD), had not merged by 21:02Z: origin/main at f119b8260f, idle since 18:25Z, PR head 6235dda2dd unchanged since 16:44Z. Step (1), the fire pacer plus gh_read.refusal_wait, is handed off at 8da8d6674beed590e21af0e281cfe37ccc30afde. Should (2), the churn_guard back-off, land as a part-2 dispatch from main once 4127 merges? It is built and verified against 6235dda2dd: the re-apply script below, run as `python3 apply_cg.py <checkout>` on a main that holds 4127 and this head's gh_read.py, gives churn_guard self-test 151 checks, 0 failed, with a byte-identical replay.

Waiting command: until git fetch -q origin main && git cat-file -e origin/main:tools/audit/seat/churn_guard.py; do sleep 75; done
Last lines: not yet 20:57:35 main f119b8260f 3 hours ago; still not landed 21:02:06

```python
"""Re-apply R11-CI-RATE-BUDGET's churn_guard edits onto the gh_pages shape (PR 4127 at 6235dda2)."""
import sys
from pathlib import Path
root = Path(sys.argv[1])
p = root / "tools/audit/seat/churn_guard.py"
s = p.read_text()
def rep(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b, 1)
rep('''exit 2, and writes no memory: never partial lines.
''', '''exit 2, and writes no memory: never partial lines. A read refused by a rate limit (a 429, or a
403 naming one; gh_read.refusal_wait) is the line `churn: UNREADABLE RATE-LIMITED <what>; no read
before <UTC>`, exit 2, and persists that reset as the memory's `not_before`; a pass before it
prints `churn: UNREADABLE RATE-LIMITED held until <UTC>: no read before the reset`, exit 2, and
makes no call at all (R11-CI-RATE-BUDGET: a refused pass re-run every 900 s spent the open-PR
list before each next refusal). No in-tree caller loops over `scan`; the beat row is its caller.
''')
rep('''import roster_lib  # noqa: E402
''', '''import roster_lib  # noqa: E402
import gh_read  # noqa: E402  -- the rate rule's one owner: refusal_wait
''')
rep('''class Unreadable(Exception):
    pass
''', '''class Unreadable(Exception):
    pass


class RateLimited(Unreadable):
    """A read refused by a rate limit: no GitHub read before `not_before` (epoch)."""
    def __init__(self, what: str, not_before: float):
        super().__init__(f"{what}; no read before {_utc(not_before)}")
        self.not_before = not_before


def _utc(epoch: float) -> str:
    return datetime.datetime.fromtimestamp(epoch, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def halt_if_limited(what: str, rc: int, out: str, run, now: float) -> None:
    """Raise RateLimited when a failed read is a rate-limit refusal (a 429, or a 403 naming a
    rate limit), its not-before the reset gh_read.refusal_wait reads; any other failure returns."""
    wait = gh_read.refusal_wait(out, run, lambda: now) if rc else None
    if wait is not None:
        raise RateLimited(f"{what} refused by a rate limit", now + wait)
''')
rep('''def gh_pages(run, path: str, what: str, pick=lambda got: got) -> list:
    """Every page of one paginated gh read (per_page=100, from page 1); Unreadable names `what`."""
    items, page = [], 1
    while True:
        rc, out = run(["gh", "api", f"{path}per_page=100&page={page}"])
''', '''def gh_pages(run, path: str, what: str, pick=lambda got: got, *, now: float) -> list:
    """Every page of one paginated gh read (per_page=100, from page 1); Unreadable names `what`,
    RateLimited a rate-limit refusal."""
    items, page = [], 1
    while True:
        rc, out = run(["gh", "api", f"{path}per_page=100&page={page}"])
        halt_if_limited(what, rc, out, run, now)
''')
rep('''    prs = gh_pages(run, f"repos/{repo}/pulls?state=open&", "open pull requests")''',
    '''    prs = gh_pages(run, f"repos/{repo}/pulls?state=open&", "open pull requests", now=now)''')
rep('''                   "owed-reds", "--repo", repo])
    if rc != 0:''', '''                   "owed-reds", "--repo", repo])
    halt_if_limited("owed-reds", rc, out, run, now)
    if rc != 0:''')
rep('''check_reds(repo, c[0], cache, run) for c in commits''', '''check_reds(repo, c[0], cache, run, now=now) for c in commits''')
rep('''def check_reds(repo: str, sha: str, cache: dict, run=sh) -> list:''', '''def check_reds(repo: str, sha: str, cache: dict, run=sh, *, now: float) -> list:''')
rep('''f"check-runs {sha[:12]}",
                    lambda got: got["check_runs"])''', '''f"check-runs {sha[:12]}",
                    lambda got: got["check_runs"], now=now)''')
rep('''        out(f"churn: UNREADABLE memory {memory}: {e}")
        return 2
    try:
        cache = dict(mem.get("checks", {}))
        world = read_world(repo, checkout, roster_ref, cache, now, run)
    except Unreadable as e:
        out(f"churn: UNREADABLE {e}")
        return 2
    mem["checks"] = cache''', '''        out(f"churn: UNREADABLE memory {memory}: {e}")
        return 2
    held = mem.get("not_before", 0)
    if now < held:  # a rate-limit refusal's reset not yet reached: no call at all
        out(f"churn: UNREADABLE RATE-LIMITED held until {_utc(held)}: no read before the reset")
        return 2
    try:
        cache = dict(mem.get("checks", {}))
        world = read_world(repo, checkout, roster_ref, cache, now, run)
    except RateLimited as e:
        out(f"churn: UNREADABLE RATE-LIMITED {e}")
        save(memory, dict(mem, not_before=e.not_before))
        return 2
    except Unreadable as e:
        out(f"churn: UNREADABLE {e}")
        return 2
    mem.pop("not_before", None)
    mem["checks"] = cache''')
rep('''    for ln in emitted + events:
        out(ln)
    d = os.path.dirname(os.path.abspath(memory))
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".churn.")
    with os.fdopen(fd, "w") as fh:
        json.dump(mem, fh, sort_keys=True)
    os.replace(tmp, memory)
    return 0
''', '''    for ln in emitted + events:
        out(ln)
    save(memory, mem)
    return 0


def save(memory: str, mem: dict) -> None:
    """The memory, replaced whole."""
    d = os.path.dirname(os.path.abspath(memory))
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".churn.")
    with os.fdopen(fd, "w") as fh:
        json.dump(mem, fh, sort_keys=True)
    os.replace(tmp, memory)
''')
p.write_text(s)

# the self-test
p = root / "tools/audit/seat/churn_guard_selftest.py"
s = p.read_text()
rep('''        mem, lines = Path(d) / "bad-mem.json", []
''', '''        res.update(rate_limit_cases(cg, co, Path(d), fake, seen))
        mem, lines = Path(d) / "bad-mem.json", []
''')
rep('''

MUTANTS = {''', '''

RESET = NOW + 1200  # the core bucket's reset the stubbed rate_limit names


def rate_limit_cases(cg, co, d: Path, fake, seen) -> "dict[str, bool]":
    """R11-CI-RATE-BUDGET: a rate-limit refusal persists a not-before at the reset, and the next
    pass before it makes zero calls; any other failure keeps the UNREADABLE path."""
    res = {}
    primary = ("{\\"message\\":\\"API rate limit exceeded for user ID 1.\\"}\\n"
               "gh: API rate limit exceeded for user ID 1. (HTTP 403)\\n")

    def limited(reply, at="/pulls?"):
        inner = fake()

        def run(argv, cwd=None):
            if argv == ["gh", "api", "rate_limit"]:
                seen.append(argv)
                return 0, json.dumps({"resources": {"core": {"limit": 5000, "remaining": 0, "reset": int(RESET)}}})
            if any(at in str(x) for x in argv):
                seen.append(argv)
                return 1, reply
            return inner(argv, cwd)
        return run
    hooks = lambda: (lambda: [], lambda r: None)  # noqa: E731

    def scan(run, mem, now=NOW):
        lines = []
        before = len(seen)
        rc = cg.scan("o/r", str(co), str(mem), "origin/main", now, run, hooks, lines.append)
        return rc, lines, seen[before:]
    for tag, reply, at in (("a primary 403", primary, "/pulls?"), ("a 429", "gh: HTTP 429\\n", "/pulls?"),
                           ("a 403 on check-runs", primary, "/check-runs"),
                           ("owed-reds refused by a 403", "REFUSE ruleset: " + primary, "merge_train.py")):
        mem = d / f"rl-{tag.replace(' ', '-')}.json"
        rc, lines, calls = scan(limited(reply, at), mem)
        res[f"rate limit: {tag} is one UNREADABLE RATE-LIMITED line, rc 2, naming the reset, its not-before kept"] = (
            rc == 2 and len(lines) == 1 and lines[0].startswith("churn: UNREADABLE RATE-LIMITED ")
            and cg._utc(RESET) in lines[0] and json.loads(mem.read_text()).get("not_before") == RESET)
        rc, lines, calls = scan(limited(reply, at), mem, RESET - 1)
        res[f"rate limit: after {tag} the next pass before the reset makes zero calls, one held line, rc 2"] = (
            rc == 2 and calls == [] and lines == [f"churn: UNREADABLE RATE-LIMITED held until {cg._utc(RESET)}: no read before the reset"])
    mem = d / "rl-a-primary-403.json"
    rc, lines, calls = scan(fake(), mem, RESET)
    res["rate limit: at the reset the pass reads again, levels, and drops the not-before"] = (
        rc == 0 and any(c[0] == "gh" and "/pulls?" in c[2] for c in calls) and any(ln.startswith("LEVEL ") for ln in lines)
        and "not_before" not in json.loads(mem.read_text()))
    rc, lines, calls = scan(fake(), d / "rl-clean.json", NOW)
    res["rate limit null: a pass with no refusal reads no rate_limit and keeps no not-before"] = (
        rc == 0 and ["gh", "api", "rate_limit"] not in calls and "not_before" not in json.loads((d / "rl-clean.json").read_text()))
    for tag, reply in (("a permission 403", "gh: Resource not accessible by integration (HTTP 403)\\n"),
                       ("a 502", "gh: HTTP 502\\n")):
        mem = d / f"rl-null-{tag.replace(' ', '-')}.json"
        rc, lines, calls = scan(limited(reply), mem)
        rc2, lines2, calls2 = scan(limited(reply), mem, NOW + 1)
        res[f"rate limit null: {tag} keeps today's UNREADABLE line, writes no memory, and the next pass reads again"] = (
            rc == rc2 == 2 and len(lines) == 1 and lines[0].startswith("churn: UNREADABLE open pull requests")
            and not mem.exists() and any(c[0] == "gh" and "/pulls?" in c[2] for c in calls2))
    return res


MUTANTS = {''')
rep('''    "tried_pair": (''', '''    "rl_held_bound": ("    if now < held:", "    if now <= held:", "rate limit: at the reset the pass reads again, levels, and drops the not-before"),
    "rl_held_off": ("    if now < held:", "    if False:",
                    "rate limit: after a primary 403 the next pass before the reset makes zero calls, one held line, rc 2"),
    "rl_reset_arith": ('raise RateLimited(f"{what} refused by a rate limit", now + wait)',
                       'raise RateLimited(f"{what} refused by a rate limit", now)',
                       "rate limit: a primary 403 is one UNREADABLE RATE-LIMITED line, rc 2, naming the reset, its not-before kept"),
    "rl_classify": ('    if wait is not None:\\n        raise RateLimited(f"{what} refused by a rate limit", now + wait)',
                    '    if rc:\\n        raise RateLimited(f"{what} refused by a rate limit", now + (wait or 0.0))',
                    "rate limit null: a permission 403 keeps today's UNREADABLE line, writes no memory, and the next pass reads again"),
    "rl_pages": ("        halt_if_limited(what, rc, out, run, now)\\n", "",
                 "rate limit: a 429 is one UNREADABLE RATE-LIMITED line, rc 2, naming the reset, its not-before kept"),
    "rl_owed_reds": ('    halt_if_limited("owed-reds", rc, out, run, now)\\n', "",
                     "rate limit: owed-reds refused by a 403 is one UNREADABLE RATE-LIMITED line, rc 2, naming the reset, its not-before kept"),
    "rl_drop": ('    mem.pop("not_before", None)\\n', "",
                "rate limit: at the reset the pass reads again, levels, and drops the not-before"),
    "tried_pair": (''')
p.write_text(s)

p = root / "tools/audit/seat/instruments/churn_guard.py.md"
s = p.read_text()
rep('''  2 included: RR is never silently 0). Limits:''', '''  2 included: RR is never silently 0); a read refused by a rate limit (a 429, or
  a 403 naming one, classified by `gh_read.refusal_wait`) is instead `churn:
  UNREADABLE RATE-LIMITED <what>; no read before <UTC>`, with the reset kept as
  the memory's `not_before`, and every pass before it prints one `held until`
  line, exit 2, and makes zero calls (R11-CI-RATE-BUDGET). Limits:''')
p.write_text(s)
p = root / "tools/audit/seat/churn_guard_selftest.py"
s = p.read_text()
for a, b in (('cg.gh_pages(run, "repos/o/r/pulls?state=open&", "w")', 'cg.gh_pages(run, "repos/o/r/pulls?state=open&", "w", now=NOW)'),
             ('cg.gh_pages(run, "p?", "w") == [1] * 99', 'cg.gh_pages(run, "p?", "w", now=NOW) == [1] * 99'),
             ('cg.gh_pages(run, "p?", what, pick)', 'cg.gh_pages(run, "p?", what, pick, now=NOW)'),
             ('cg.check_reds("o/r", sha(1), cache, checks(pending))', 'cg.check_reds("o/r", sha(1), cache, checks(pending), now=NOW)'),
             ('cg.check_reds("o/r", sha(1), cache, checks(done))', 'cg.check_reds("o/r", sha(1), cache, checks(done), now=NOW)')):
    rep(a, b)
p.write_text(s)
print("applied")
```

body_push.sh r11-ci-rate-budget <BODY.md> at code 8da8d6674beed590e21af0e281cfe37ccc30afde exited 4; the refused body is kept at handoff-wip/r11-ci-rate-budget-body ba979ce312. Its output:

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: R11-CI-RATE-BUDGET at 8da8d6674bee, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-CI-RATE-BUDGET body item b3addf43: not in its brief or carries: '- `dev/programme/rosters/wave-r11-groups.json`, group R11-CI-RATE-BUDGET: (2), the churn_guard rate-'
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-ci-rate-budget-body ba979ce3122e3e04922d3d7697ad07870dbf83c4
```
