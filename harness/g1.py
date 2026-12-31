"""Reviewer 4's own G1 harness. usage: g1.py <tree>. The real lock, a synthetic PyPI (no network).
Each row: verify_bundle's rc, whether every automerge clause then refuses, and the pins its problems name."""
import importlib.util, io, json, sys, urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path
T = Path(sys.argv[1])
s = importlib.util.spec_from_file_location("h", T / "tools/ci/ha_typing_bump.py")
h = importlib.util.module_from_spec(s); s.loader.exec_module(h)
LOCK = (T / h.LOCK_REL).read_text(); BUD = json.loads((T / "tests/typing_budgets.json").read_text())
OWN = (T / ".github/CODEOWNERS").read_text(); PINS = h.lock_stanzas(LOCK)
HA = PINS["homeassistant"][0]; NEXT = "2099.1.0"; NOW = datetime(2099, 2, 1, tzinfo=timezone.utc); X = "e" * 64
pin = lambda n, v: f"{n}=={v} \\\n    --hash=sha256:{X}\n"
def lock(add=(), **moves):
    t = LOCK
    for k, v in {"homeassistant": NEXT, **moves}.items():
        k = k.replace("_", "-"); assert k in PINS, k
        t = t.replace(PINS[k][1] + "\n", pin(k, v))
    return t + "".join(pin(n, v) for n, v in add)
class Resp(io.BytesIO):
    status = 200
def run(new, req, age=100, target=NEXT):
    def opener(r, timeout=0):
        u = r.full_url
        if "api.github.com" in u: return Resp(b"{}")
        n, v = u.split("/pypi/")[1].split("/")[:2]; k = h._dist_key(n)
        if req.get(k) == 404: raise urllib.error.HTTPError(u, 404, "", {}, None)
        up = (NOW - timedelta(hours=age)).isoformat()
        return Resp(json.dumps({"info": {"yanked": False, "requires_dist": req.get(k)}, "urls": [
            {"packagetype": "bdist_wheel", "filename": f"{n}-{v}-py3-none-any.whl", "yanked": False,
             "digests": {"sha256": X}, "upload_time_iso_8601": up}]}).encode())
    rc, rep = h.verify_bundle(LOCK, new, "", BUD, target, docker_ver=target, now=NOW, opener=opener)
    H = "1" * 40; R = "o/r"; repo = {"full_name": R}
    pr = {"state": "open", "draft": False, "mergeable": True, "user": {"login": h.AUTHOR, "type": "Bot", "id": h.AUTHOR_ID},
          "head": {"ref": h.STANDING, "sha": H, "repo": repo}, "base": {"ref": "main", "repo": repo}}
    why = h.verify_automerge(pr, [{"filename": h.LOCK_REL, "status": "modified", "previous_filename": None}], [{"sha": H}],
                             LOCK, new, BUD, OWN, rep, 0, "on", R, H, new)
    return rc, bool(why), [p for p in rep["problems"] if "require" in p]
two = [("aaa-one", "1.0"), ("bbb-two", "1.0")]
ROWS = [  # name, lock, requires_dist by pin, wanted: accepted?, names
 ("ordinary: homeassistant alone", lock(), {"homeassistant": ["aiohttp>=3"]}, True, []),
 ("ordinary: with a new dependency and its own", lock(two), {"homeassistant": ["AAA.one>=1"], "aaa-one": ["bbb_two"]}, True, []),
 ("ordinary: a pin up beside it", lock(attrs="99.0"), {"homeassistant": ["attrs==99.0"], "attrs": []}, True, []),
 ("a pin down, the target names it", lock(attrs="1.0"), {"homeassistant": ["attrs==1.0"], "attrs": []}, True, []),
 ("ADDED, nobody requires it", lock(two[:1]), {"homeassistant": ["attrs==1"], "aaa-one": []}, False, ["aaa-one"]),
 ("ADDED, a longer name is required", lock(two[:1]), {"homeassistant": ["aaa-one-extra==1"], "aaa-one": []}, False, ["aaa-one"]),
 ("ADDED, an unchanged pin's name only", lock(two[:1]), {"homeassistant": [], "attrs": ["aaa-one"], "aaa-one": []}, False, ["aaa-one"]),
 ("ADDED, the target's list unread", lock(two[:1]), {"homeassistant": None, "aaa-one": []}, False, ["aaa-one"]),
 ("DOWN, nobody requires it", lock(attrs="1.0"), {"homeassistant": [], "attrs": []}, False, ["attrs"]),
 ("DOWN, the target allows it by range only", lock(attrs="1.0"), {"homeassistant": ["attrs>=1.0"], "attrs": []}, False, ["attrs"]),
 ("DOWN, another changed pin asks for it", lock(attrs="1.0", yarl="99.0"), {"homeassistant": [], "yarl": ["attrs==1.0"], "attrs": []}, False, ["attrs"]),
 ("DOWN, a pre-release of the same version", lock(attrs=PINS["attrs"][0] + "rc1"), {"homeassistant": [], "attrs": []}, False, ["attrs"]),
 ("TWO ADDED, naming each other", lock(two), {"homeassistant": [], "aaa-one": ["bbb-two"], "bbb-two": ["aaa-one"]}, False, ["aaa-one", "bbb-two"]),
 ("ADDED, naming itself and the target", lock(two[:1]), {"homeassistant": [], "aaa-one": ["aaa-one[x]", "homeassistant"]}, False, ["aaa-one"]),
]
bad = 0
for n, l, req, ok, names in ROWS:
    rc, refused, p = run(l, req)
    good = (rc == 0 and not refused) if ok else (rc == 1 and refused and len(p) == len(names) and all(any(x + "==" in q for q in p) for x in names))
    bad += not good
    print(f"{'ok ' if good else 'NOT'} {n}: rc={rc} automerge {'refused' if refused else 'accepted'}; {p}")
print(f"{len(ROWS)} rows, {bad} not as wanted"); print("epochs in the real lock:", sum("!" in v for v, _ in PINS.values()))
