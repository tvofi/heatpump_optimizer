"""mut.py: hand mutants of the new lines of common.py against every stored hub check of tests/arch_score.py."""
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE / "mutt/tools/audit/archscore/metrics/common.py"
SRC = (HERE / "new/tools/audit/archscore/metrics/common.py").read_text()
MUT = {
    "inert": ("return frozenset(out)\n\n    # -- write sites", "return  frozenset(out)\n\n    # -- write sites"),
    "one environment for all": ("self._handed_callables(bound)\n", "EMPTY\n"),
    "a partial's callable is not looked at": ('while r[0] == "part":\n                    r = r[1]\n                if r[0] in _CALLABLE:\n                    out',
                                              'if r[0] in _CALLABLE:\n                    out'),
    "a new environment misses what nested defs were handed": ('for e in ours.values() for k, r in e.items() if ":" in k', 'for e in () for k, r in e.items()'),
    "a new environment is not queued": ("                    work[cq, by] = None\n            for by", "            for by"),
    "a change is not queued": ("                if changed:\n                    work[cq, by] = None", "                pass"),
    "a nested def is told to one environment": ("into = envs[cq]\n", "into = dict(list(envs[cq].items())[:1])\n"),
    "only the last environment is returned": ("            penv[q] = {}\n            for env in ours.values():", "            penv[q] = {}\n            for env in list(ours.values())[-1:]:"),
    "the key keeps the bound object": ("out.add((p, r[:2]))", "out.add((p, r))"),
    "the key forgets the parameter": ("out.add((p, r[:2]))", 'out.add(("", r[:2]))'),
    "a first change is not queued (own receiver)": ("changed |= self._grow(new, pkg.funcs[cq].params[0], role[2])", "self._grow(new, pkg.funcs[cq].params[0], role[2])"),
}
RUN = ("import sys; sys.path[:0]=['mutt/tests','mutt/tests/hastub','mutt/tools/audit']; import arch_score as A\n"
       "for n in ('hub_spellings','hub_r12_spellings','hub_corpus','hub_r12_precision','hub_reaches','hub_objects_join','hub_forwarders','hub_ways_in'):\n"
       "    getattr(A,n)()\n")
names = sys.argv[1:] or MUT
for name in names:
    a, b = MUT[name]
    n = SRC.count(a)
    if n != 1:
        print(f"NOT APPLIED ({n})\t{name}", flush=True)
        continue
    F.write_text(SRC.replace(a, b))
    try:
        r = subprocess.run([sys.executable, "-c", RUN], cwd=HERE, capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        print(f"TIMEOUT\t{name}", flush=True)
        continue
    bad = re.findall(r"^\s*(?:FAIL|not ok|XX|BAD).*$", r.stdout, re.M)
    ok = len(re.findall(r"^\s*(?:ok|PASS)\b.*$", r.stdout, re.M))
    print(f"rc {r.returncode}\tok {ok}\tfail {len(bad)}\t{name}\t{(bad or [r.stderr[-200:]])[0][:170]}", flush=True)
