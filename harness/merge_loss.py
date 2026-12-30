"""Lines a merge lost, reverted or doubled: per merge commit in a PR's range, per file.

A line added by either parent since the merge base that the merge result does
not hold (LOST), a line a parent deleted that the result still holds
(REVIVED), and a check name the result holds more often than either parent
(DOUBLED). argv: <first> <last> <main>; reads git only.
"""
import collections
import functools
import re
import subprocess
import sys


def git(*a, ok=False):
    r = subprocess.run(["git", *a], capture_output=True, text=True, errors="replace")
    return r.stdout if r.returncode == 0 or ok else ""


@functools.lru_cache(None)
def lines(rev, path):
    return collections.Counter(x.strip() for x in git("show", f"{rev}:{path}").splitlines() if len(x.strip()) > 12)


NAME = re.compile(r'R\.(?:check|eq|close|skip)\w*\(\s*f?"((?:[^"\\]|\\.){12,})"', re.S)


@functools.lru_cache(None)
def names(rev, path):
    return collections.Counter(NAME.findall(git("show", f"{rev}:{path}")))


first, last, main = sys.argv[1:4]
merges = [m.split() for m in git("rev-list", "--merges", "--parents", f"{first}..{last}").splitlines()]
for m, *ps in merges:
    if len(ps) != 2:
        continue
    a, b = ps
    subj = git("log", "-1", "--format=%h %s", m).strip()
    base = git("merge-base", a, b).split()[:1]
    if not base:
        continue
    base = base[0]
    ca = set(git("diff", "--name-only", "--no-renames", base, a).split("\n")) - {""}
    cb = set(git("diff", "--name-only", "--no-renames", base, b).split("\n")) - {""}
    am = set(git("diff", "--name-only", "--no-renames", a, m).split("\n"))
    bm = set(git("diff", "--name-only", "--no-renames", b, m).split("\n"))
    # one-sided files must equal that side; two-sided need a line look
    odd = [p for p in sorted(ca - cb) if p in am] + [p for p in sorted(cb - ca) if p in bm]
    out = []
    if odd:
        out.append(f"  one-sided files that differ from their side: {odd[:20]} ({len(odd)})")
    for p in sorted(ca & cb):
        if p.endswith("closures.json") or "/mutation_ledger/" in p:
            continue
        B, A, C, M = (lines(r, p) for r in (base, a, b, m))
        lost = [x for x in (set(A) | set(C)) - set(B) if not M[x]]
        # a line one side added and the other side never had
        gone = sorted(lost)
        rev = sorted(x for x in B if M[x] and (not A[x] or not C[x]))
        NA, NC, NM, NB = names(a, p), names(b, p), names(m, p), names(base, p)
        dbl = [n for n in NM if NM[n] > max(NA[n], NC[n])]
        lostn = [n for n in set(NA) | set(NC) if not NM[n] and n not in NB]
        dropn = [n for n in NB if not NM[n] and NA[n] and NC[n]]
        if gone or rev or dbl or lostn or dropn:
            out.append(f"  {p}: lost {len(gone)} revived {len(rev)} doubled-checks {len(dbl)} lost-checks {len(lostn)} dropped-checks {len(dropn)}")
            for tag, xs in (("LOST-CHECK", lostn), ("DROPPED-CHECK", dropn), ("DOUBLED", dbl)):
                out += [f"     {tag} {x[:170]!r}  on-main={git('grep', '-lF', x[:60].split(chr(34))[0].splitlines()[0], main, '--', 'tests', ok=True).split()[:2]}" for x in xs[:15]]
            if not p.startswith("tests/mutation"):
                out += [f"     lost {x[:150]}" for x in gone[:12]] + [f"     revived {x[:150]}" for x in rev[:8]]
    print(f"== {subj}\n   parents {a[:10]} {b[:10]} base {base[:10]}")
    print("\n".join(out) if out else "   clean", flush=True)
