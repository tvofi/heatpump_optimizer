"""Reviewer 4: take one new condition away, run the bump section of tests/entities.py (sliced by the second
review's mk.py) plus its CI-17 cache check. usage: five.py <tree at the head> <mk.py> <scratch>"""
import concurrent.futures as cf, os, shutil, subprocess, sys
from pathlib import Path
T, MK, W = Path(sys.argv[1]), Path(sys.argv[2]).resolve(), Path(sys.argv[3])
WF, TOOL = ".github/workflows/ha-typing-bump.yml", "tools/ci/ha_typing_bump.py"
M = [("control", None, "", ""),
 ("1 the new rule is not called", TOOL, "    problems.extend(unrequired_moves(old_pins, changed, requires, target))\n", ""),
 ("2 publish does not compare the lock's digest", WF, '          [ "$got" = "$LOCK_SHA256" ] || die "the downloaded lock is not the one prepare sealed"\n', ""),
 ("3 publish starts whatever check answered", WF, "      && needs.check.result == 'success'\n", ""),
 ("4 new releases may be built from source", TOOL, '"--only-binary", ":all:", ', ""),
 ("5 prepare restores a pip cache", WF, '          python-version: "3.14"\n\n      - name: Resolve', '          python-version: "3.14"\n          cache: pip\n          cache-dependency-path: tests/requirements-*.txt\n\n      - name: Resolve'),
 ("6 check takes the artifact by name", WF, "          artifact-ids: ${{ needs.prepare.outputs.lock_artifact }}\n          path: tests\n", "          name: ha-typing-bump-lock\n          path: tests\n"),
 ("7 an added pin counts as reached from an unread list", TOOL, "        for req in requires[key] or []:", "        for req in requires[key] or list(changed):"),
 ("8 check gets a secret", WF, "        id: mypy\n        run: |", "        id: mypy\n        env:\n          X: ${{ secrets.HPO_RECORD_PEM }}\n        run: |"),
 ("9 an empty base digest is let through", WF, '          [ -n "$BASE_LOCK_SHA256" ] || die "prepare gave no base lock sha"\n', ""),
 ("10 prepare may use pip's cache folder", WF, '          PIP_NO_CACHE_DIR: "1"\n', ""),
]
PIPC = ("import ast;src=open('tests/entities.py').read();"
        "i=src.index('_PIPCACHE_DEP =');j=src.index('    return out', src.index('def _pipcache_defects'))+15;"
        "import re,fnmatch,yaml,sys;exec(src[i:j]);"
        "J=yaml.safe_load(open('.github/workflows/ha-typing-bump.yml'))['jobs'];d=_pipcache_defects({k:v['steps'] for k,v in J.items()});print(d);sys.exit(bool(d))")
def lane(k):
    d = W / str(k)
    shutil.copytree(T, d, ignore=shutil.ignore_patterns(".git")); out = []
    e = {**os.environ, "PYTHONPATH": "tests/hastub:tests"}
    subprocess.run([sys.executable, str(MK)], cwd=d, check=True, capture_output=True)
    for i, (n, rel, a, b) in enumerate(M):
        if i % 4 != k: continue
        if rel:
            s = (T / rel).read_text(); assert s.count(a) == 1, (n, s.count(a)); (d / rel).write_text(s.replace(a, b))
        p = subprocess.run([sys.executable, "tests/_ha.py"], cwd=d, env=e, capture_output=True, text=True)
        q = subprocess.run([sys.executable, "-c", PIPC], cwd=d, env=e, capture_output=True, text=True)
        out.append((i, n, p.returncode, (p.stdout + p.stderr).strip().splitlines()[-3:], q.returncode, (q.stdout + q.stderr).strip()[-170:]))
        if rel: shutil.copyfile(T / rel, d / rel)
    return out
with cf.ThreadPoolExecutor(4) as ex: R = sorted(sum(ex.map(lane, range(4)), []))
for _, n, rc, o, qrc, qo in R:
    print(f"{'RED ' if rc or qrc else 'pass'} {n}: section rc={rc} {' | '.join(x.strip()[:150] for x in o)}; cache check rc={qrc} {qo if qrc else ''}")
