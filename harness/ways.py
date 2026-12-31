"""Reviewer's own harness: every way to an unattended merge under 24 h, and the switch.

    python3 ways.py <checkout>

Real lock of the checkout, a synthetic PyPI/GitHub, then verify_bundle -> verify_automerge -> land
with a synthetic GitHub API that records writes. Prints one row per case: age read, cooldown, writes."""
import importlib.util, io, json, re, sys, tempfile, urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path

root = Path(sys.argv[1]).resolve()
spec = importlib.util.spec_from_file_location("htb", root / "tools/ci/ha_typing_bump.py")
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)

OLD = h.read_exact(root / h.LOCK_REL)
BUDGET = json.loads((root / "tests/typing_budgets.json").read_text())
OWNERS = (root / ".github/CODEOWNERS").read_text()
NOW = datetime(2027, 1, 20, 12, 0, tzinfo=timezone.utc)
REPO, HEAD = "o/r", "a" * 40
stanzas = h.lock_stanzas(OLD)
oldv = stanzas["homeassistant"][0]
y, m, p = (int(x) for x in oldv.split("."))
NEWV = f"{y}.{m}.{p + 1}"
DIG = "b" * 64
newst = f"homeassistant=={NEWV} \\\n    --hash=sha256:{DIG}"
NEW = OLD.replace(stanzas["homeassistant"][1], newst)
assert NEW != OLD


def iso(hours):
    return (NOW - timedelta(hours=hours)).isoformat().replace("+00:00", "Z")


def fil(t, **k):
    d = {"packagetype": "bdist_wheel", "filename": "homeassistant-1-py3-none-any.whl", "yanked": False,
         "digests": {"sha256": DIG}, "upload_time_iso_8601": t}
    d.update(k)
    return {a: b for a, b in d.items() if b != "DROP"}


class Resp(io.BytesIO):
    status = 200


def opener(files, gh=200, pypi=200, raw=None):
    def go(req, timeout=0):
        u = req.full_url
        if "pypi.org" in u:
            if pypi == 0:
                raise OSError("down")
            if pypi != 200:
                raise urllib.error.HTTPError(u, pypi, "x", {}, None)
            return Resp(raw if raw is not None else
                        json.dumps({"info": {"yanked": False, "requires_dist": []}, "urls": files}).encode())
        if gh == 0:
            raise OSError("down")
        if gh != 200:
            raise urllib.error.HTTPError(u, gh, "x", {}, None)
        return Resp(b"{}")
    return go


def run(files, docker="", switch="on", **kw):
    rc, rep = h.verify_bundle(OLD, NEW, h.sha256_text(OLD), BUDGET, NEWV, docker_ver=docker, now=NOW,
                              opener=opener(files, **kw))
    writes = []
    pr = {"user": {"login": h.AUTHOR, "type": "Bot", "id": h.AUTHOR_ID}, "state": "open", "draft": False,
          "mergeable": True, "head": {"ref": h.STANDING, "sha": HEAD, "repo": {"full_name": REPO}},
          "base": {"ref": "main", "repo": {"full_name": REPO}}}

    def call(method, path, header, body=None):
        if method != "GET":
            writes.append(path.rsplit("/", 1)[1])
            return 200, {}
        if "/reviews" in path:
            return 200, []
        if "/files" in path:
            return 200, [{"filename": h.LOCK_REL, "status": "modified"}]
        if "/commits?" in path:
            return 200, [{"sha": HEAD}]
        if "check-runs" in path:
            return 200, {"check_runs": [{"id": 1, "name": "gate", "head_sha": HEAD, "status": "completed",
                                         "conclusion": "success", "app": {"slug": "github-actions"}}]}
        return 200, pr
    f = Path(tempfile.gettempdir()) / "unused"
    lrc, lines = h.land(1, HEAD, REPO, {"author": f, "checks": f, "approver": f},
                        lambda a, b, c: h.verify_automerge(a, b, c, OLD, NEW, BUDGET, OWNERS, rep, 0, switch,
                                                           REPO, HEAD, NEW), call=call)
    ha = (rep.get("packages") or {}).get("homeassistant") or {}
    return rc, ha.get("age_hours"), ha.get("required_hours"), rep.get("cooldown_ok"), rep.get("triple_origin"), \
        "MERGED" if "merge" in writes else "no", lines[0][:95]


A = dict(docker=NEWV)
cases = [  # name, files, kwargs, merge expected
    ("control: 25 h, all origins agree", [fil(iso(25))], A, True),
    ("control: 25 h, image unread", [fil(iso(25))], {}, True),
    ("exactly 24 h, agreed", [fil(iso(24))], A, True),
    ("23.9 h, agreed", [fil(iso(23.9))], A, False),
    ("7 h, agreed (accepted before the change)", [fil(iso(7))], A, False),
    ("7 h, image unread", [fil(iso(7))], {}, False),
    ("7 h, image is another release", [fil(iso(7))], dict(docker=oldv), False),
    ("7 h, GitHub release 404", [fil(iso(7))], dict(gh=404, **A), False),
    ("7 h, GitHub down", [fil(iso(7))], dict(gh=0, **A), False),
    ("7 h, source only, agreed", [fil(iso(7), packagetype="sdist", filename="x.tar.gz")], A, False),
    ("time stamp absent", [fil("DROP")], A, False),
    ("time stamp null", [fil(None)], A, False),
    ("time stamp empty", [fil("")], A, False),
    ("time stamp is words", [fil("yesterday")], A, False),
    ("time stamp is a number", [fil(1500000000)], A, False),
    ("time stamp in the future", [fil(iso(-48))], A, False),
    ("7 h, other zone spelled (+05:00)", [fil((NOW - timedelta(hours=7)).astimezone(timezone(timedelta(hours=5))).isoformat())], A, False),
    ("7 h, no zone given (UTC wall time)", [fil(iso(7)[:-1])], A, False),
    ("one file 80 h, one 7 h", [fil(iso(80)), fil(iso(7))], A, False),
    ("one file 80 h, a yanked one 7 h", [fil(iso(80)), fil(iso(7), yanked=True)], A, False),
    ("one file 80 h, one untimed", [fil(iso(80)), fil("DROP")], A, False),
    ("no files", [], A, False),
    ("PyPI 404", [], dict(pypi=404, **A), False),
    ("PyPI down", [], dict(pypi=0, **A), False),
    ("PyPI answers no JSON", [], dict(raw=b"<html>", **A), False),
    ("23.9996 h (1.4 s early): rounding", [fil(iso(23.9996))], A, None),
    ("date only, true age unknown", [fil((NOW - timedelta(hours=20)).date().isoformat())], A, None),
]
for v in ("on",):
    cases.append((f"switch {v!r}, 80 h", [fil(iso(80))], dict(switch=v, **A), True))
# absent and empty reach the tool as 'off' by the workflow's `|| 'off'`; both forms are driven
for v in ("off", "", "On", "ON", "true", "True", "1", "yes", " on", "on ", "on\n", "'on'", "enabled"):
    cases.append((f"switch {v!r}, 80 h", [fil(iso(80))], dict(switch=v, **A), False))

print(f"TRIPLE_ORIGIN_HOURS={h.TRIPLE_ORIGIN_HOURS} FALLBACK_HA_HOURS={h.FALLBACK_HA_HOURS}  {oldv} -> {NEWV}")
bad = 0
for name, files, kw, want in cases:
    try:
        r = run(files, **kw)
    except Exception as exc:  # a crash of the tool merges nothing, but is shown
        r = ("crash", None, None, None, None, "no", f"{type(exc).__name__}: {exc}"[:95])
    ok = want is None or (r[5] == "MERGED") == want
    bad += not ok
    print(f"{'ok  ' if ok else 'BAD ' }{'(read) ' if want is None else ''}{name:44} rc={r[0]} age={r[1]} need={r[2]} cool={r[3]} triple={r[4]} -> {r[5]} | {r[6]}")
print(f"unexpected: {bad} of {len(cases)}")
sys.exit(bool(bad))
