#!/usr/bin/env python3
"""Candidate-pair enumerator for D11 M3 duplication (round 12, seat D11-s2).

Metric: cross-file pairs of D6 text units (text_ledger.py units --dim D6 over the
policy corpus) whose normalized similarity reaches a threshold.  Two similarity
measures per pair, a pair is a candidate when EITHER reaches its threshold:
  CC = content-word containment |A&B|/min(|A|,|B|), both >= 8 content words (--contain)
  J3 = Jaccard of word 3-shingles (verbatim / near-verbatim restatement)
  JC = Jaccard of content-word sets, units with >= 6 content words (paraphrase)
.claude/rules/<x>.md is mapped onto its source dev/governance/rules/<x>.md
(rules_sync.mjs --check holds the copy), so a copy is never paired with its source.

Command (from worktree root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D11/s2/dup_pairs.py \
      [--j3 0.2] [--jc 0.35] [--contain C] [--null shuffle|none] [--sweep] [--out FILE]
Count keys: RESULT universe=<units> RESULT candidate_pairs=<n> RESULT units_in_pairs=<n>
Baseline sha 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: claude sandbox (linux).
Expected at baseline (defaults): universe=4141, universe_excl_rule_copies=3763, candidate_pairs=345, units_in_pairs=340 (exact, deterministic); --null shuffle: candidate_pairs=0.
--null shuffle: every unit's words are replaced by words drawn (seeded) from the corpus
unigram distribution, same length: the chance level of both measures.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, random, re, subprocess, sys, tempfile
os.environ["HPO_PLANDATA"] = tempfile.mkdtemp(prefix="dup_pairs_plandata_")  # private, before any Node call
from collections import defaultdict
sys.path.insert(0, "tools/audit")
import text_ledger  # noqa: E402

STOP = set("""a an the and or of to in on at by for with from as is are be been was were it its this that
these those which who what when where not no nor but if then than so do does did done can may must
shall should will would one each every any all only own their there here into onto out over under
up down via per has have had his her they them we you your our i me my he she also more most such
very just once same other another both either neither before after while until because how why
whose whom about against between through during without within upon off again further""".split())


def corpus_files():
    lst = subprocess.check_output(["git", "ls-files"], text=True)
    pol = subprocess.run(["node", "tools/policy/policy_lint.mjs", "--corpus-filter"], input=lst,
                         capture_output=True, text=True, check=True).stdout.split()
    extra = subprocess.check_output(["git", "ls-files", "dev/governance/decisions",
                                     "dev/programme/RULINGS.md"], text=True).split()
    return pol + extra


def toks(t):
    t = t.lower()
    t = re.sub(r"[`*_>#|\[\]()\"“”'’]", " ", t)
    return re.findall(r"[a-z0-9][a-z0-9./_-]*[a-z0-9]|[a-z0-9]", t)


def owner(path):
    if path.startswith(".claude/rules/"):
        return "dev/governance/rules/" + path[len(".claude/rules/"):]
    return path


def load(null=None):
    files = corpus_files()
    units = text_ledger.enumerate_units(".", files, "D6")
    rows = []
    for uid, line, kind, t in units:
        f = uid.split("#")[0]
        rows.append([uid, owner(f), f, line, kind, " ".join(t.split()), toks(t)])
    if null == "shuffle":
        rng = random.Random(12)
        pool = [w for r in rows for w in r[6]]
        for r in rows:
            r[6] = [rng.choice(pool) for _ in r[6]]
    return rows


def pairs(rows, j3t, jct, ct=2.0):
    sh, cw = [], []
    for r in rows:
        w = r[6]
        sh.append({tuple(w[i:i + 3]) for i in range(len(w) - 2)})
        c = {x for x in w if x not in STOP and len(x) > 2}
        cw.append(c if len(c) >= 6 else set())
    inv = defaultdict(set)
    for i, c in enumerate(cw):
        for x in c:
            inv[x].add(i)
    for i, s in enumerate(sh):
        for g in s:
            inv[g].add(i)
    out = []
    for i in range(len(rows)):
        cand = set()
        for x in cw[i] | sh[i]:
            if len(inv[x]) < 400:
                cand |= inv[x]
        for j in cand:
            if j <= i or rows[i][1] == rows[j][1] or rows[i][2].startswith(".claude/rules/") \
                    or rows[j][2].startswith(".claude/rules/"):
                continue
            a = len(sh[i] & sh[j]) / max(1, len(sh[i] | sh[j])) if sh[i] and sh[j] else 0.0
            b = len(cw[i] & cw[j]) / max(1, len(cw[i] | cw[j])) if cw[i] and cw[j] else 0.0
            c = len(cw[i] & cw[j]) / min(len(cw[i]), len(cw[j])) if cw[i] and cw[j] and min(len(cw[i]), len(cw[j])) >= 8 else 0.0
            if a >= j3t or b >= jct or c >= ct:
                out.append((i, j, round(a, 3), round(b, 3)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--j3", type=float, default=0.2)
    ap.add_argument("--jc", type=float, default=0.35)
    ap.add_argument("--contain", type=float, default=2.0, help="content-word containment threshold (>=8 words); default off")
    ap.add_argument("--null", choices=["shuffle", "none"], default="none")
    ap.add_argument("--sweep", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args()
    rows = load(a.null)
    print(f"RESULT universe={len(rows)} units")
    print(f"RESULT universe_excl_rule_copies={sum(not r[2].startswith('.claude/rules/') for r in rows)} units")
    if a.sweep:
        for j3t, jct in [(0.2, 0.35), (0.25, 0.4), (0.35, 0.5), (0.5, 0.6), (0.7, 0.8)]:
            p = pairs(rows, j3t, jct, a.contain)
            print(f"RESULT sweep_j3_{j3t}_jc_{jct}_contain_{a.contain}_pairs={len(p)}")
        return
    p = pairs(rows, a.j3, a.jc, a.contain)
    inp = {k for i, j, _, _ in p for k in (i, j)}
    print(f"RESULT candidate_pairs={len(p)} pairs")
    print(f"RESULT units_in_pairs={len(inp)} units")
    if a.out:
        with open(a.out, "w") as fh:
            for i, j, x, y in sorted(p, key=lambda t: -max(t[2], t[3])):
                ri, rj = rows[i], rows[j]
                fh.write(f"{x}\t{y}\t{ri[2]}:{ri[3]}\t{rj[2]}:{rj[3]}\t{ri[5][:300]}\t{rj[5][:300]}\n")
    print("RESULT thread_factor=1.00")


if __name__ == "__main__":
    main()
