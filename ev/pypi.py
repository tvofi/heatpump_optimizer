"""Every changed pin of #4782: are its lock hashes exactly the index's, and who pins it otherwise?"""
import json, re, subprocess, urllib.request
from concurrent.futures import ThreadPoolExecutor

HEAD, BASE = "refs/tmp/pr4782", "ed93672c0413"


def lock(ref, name):
    t = subprocess.run(["git", "show", f"{ref}:tests/{name}"], capture_output=True, text=True, check=True).stdout
    out = {}
    for m in re.finditer(r"^([A-Za-z0-9_.-]+)(?:\[[^\]]*\])?==(\S+)((?:\s*\\\n\s+--hash=sha256:[0-9a-f]{64})+)", t, re.M):
        out[m[1].lower()] = (m[2], set(re.findall(r"sha256:([0-9a-f]{64})", m[3])))
    return out


def meta(p, v):
    req = urllib.request.Request(f"https://pypi.org/pypi/{p}/{v}/json", headers={"User-Agent": "python-lock-check"})
    return json.load(urllib.request.urlopen(req, timeout=30))


for name in ("requirements-ci.txt", "requirements-typing.txt"):
    old, new = lock(BASE, name), lock(HEAD, name)
    ch = {p: v for p, v in new.items() if old.get(p) != v}
    print(f"{name}: pins {len(old)} -> {len(new)}, changed {len(ch)}, added {sorted(set(new)-set(old))}, removed {sorted(set(old)-set(new))}")
    for p, (v, h) in sorted(ch.items()):
        idx = {u["digests"]["sha256"] for u in meta(p, v)["urls"]}
        print(f"  {p} {old.get(p, ('-',))[0]} -> {v}: lock {len(h)} index {len(idx)} missing {len(idx-h)} foreign {len(h-idx)}")

new = lock(HEAD, "requirements-typing.txt")
old = lock(BASE, "requirements-typing.txt")
ch = {p for p in new if old.get(p, ("",))[0] != new[p][0]}


def reqs(kv):
    p, (v, _) = kv
    return p, meta(p, v)["info"].get("requires_dist") or []


print("requirements inside the typing lock that name a changed pin:")
try:
    from packaging.requirements import Requirement
    from packaging.utils import canonicalize_name as cn
except ImportError:
    from pip._vendor.packaging.requirements import Requirement
    from pip._vendor.packaging.utils import canonicalize_name as cn
env = {"python_version": "3.14", "python_full_version": "3.14.7", "sys_platform": "linux", "platform_system": "Linux",
       "platform_machine": "x86_64", "implementation_name": "cpython", "platform_python_implementation": "CPython", "os_name": "posix", "extra": ""}
have = {cn(p): v for p, (v, _) in new.items()}
was = {cn(p): v for p, (v, _) in old.items()}
chc = {cn(p) for p in ch}
with ThreadPoolExecutor(12) as ex:
    for p, rs in ex.map(reqs, new.items()):
        for r in rs:
            q = Requirement(r)
            if q.marker and not q.marker.evaluate(env):
                continue
            n = cn(q.name)
            if n not in have:
                print(f"  MISSING {p} needs {r}")
            elif (n in chc or cn(p) in chc) and not q.specifier.contains(have[n], prereleases=True):
                print(f"  UNMET {p} {new[p][0]} needs {q.name}{q.specifier}; lock has {have[n]} (main's lock had {was.get(n)}, {'also unmet' if n in was and not q.specifier.contains(was[n], prereleases=True) else 'met by the old pin'})")
print("done")
