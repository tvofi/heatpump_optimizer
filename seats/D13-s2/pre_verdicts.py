#!/usr/bin/env python3
"""METRIC (D13.M3): `blocked` verdicts published in [v11.0.0, baseline] that neither block-class instrument counts.
  published : tools/audit/seat/batch_build.py:read_verdicts over probe/pre-<item>-<sha8> refs, live or archived
              (batch_build's VERDICT_REF names that home; the merge route reads it). One round = one (head, class word).
  counted   : the head is blocked in review_strength.py:load (review/<pr> refs and archive tags), or in a first-line
              `Fix review: blocked <head>` of a merged pull request's comments/reviews, which is what
              policy_lint.mjs:statsHistogram reads (snapshot of fetch_window.mjs).
  landed    : the blocked head is an ancestor of the baseline, so the round was paid for work that merged.
  KEY: the 40-hex head the verdict's first line names, never a ref name.
Command (repo root):
  python3 dev/audit/rounds/round13/D13/s2/pre_verdicts.py --bus <scratch dir> --snapshot <snapshot.jsonl> [--fetch]
  --fetch makes <scratch dir> a repository borrowing this one's objects and fetches the review, verdict and probe refs.
EXPECTED, exact while the archive tags stand: pre_blocked_rounds=161 unseen_blocked_rounds=161 unseen_landed=129
  unseen_after_last_counted_block=115 counted_after_last_counted_block=0 perturbed_unseen_blocked_rounds=160
  bus_blocked=23 bus_real=13 bus_real_with_code_defect=14.
PERTURBATION (built in, in a throwaway clone): republishing ONE unseen pre verdict as a review/<pr> commit
  lowers unseen by exactly one.
Second metric: review_strength's REAL_CATCH against the taught words. PERTURBATION: adding `code-defect` to it moves
  real_blocks up by the code-defect blocks.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: cloud box B8, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, collections, json, re, subprocess, sys, tempfile, time
from pathlib import Path
ROOT = Path.cwd()
sys.path[:0] = [str(ROOT / "tools/audit/seat"), str(ROOT / "tools/ci")]
import batch_build as bb
import review_strength as rs
BASE = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
FROM, UNTIL = rs.when("2026-12-21T15:14:23Z"), rs.when("2026-12-31T19:15:35Z")
LAST_COUNTED = rs.when("2026-12-24T02:18:25Z")  # the window's last blocked verdict either instrument counts


def g(repo, *a, **k):
    return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True, check=True, **k).stdout


def fetch(bus):
    if not (bus / ".git").exists():
        subprocess.run(["git", "init", "-q", str(bus)], check=True)
        common = Path(g(ROOT, "rev-parse", "--path-format=absolute", "--git-common-dir").strip())
        (bus / ".git/objects/info/alternates").write_text(f"{common}/objects\n")
        g(bus, "remote", "add", "origin", g(ROOT, "remote", "get-url", "origin").strip())
    g(bus, "fetch", "-q", "--no-tags", "origin", "+refs/heads/probe/*:refs/remotes/origin/probe/*",
      *(f"+refs/tags/archive/{f}/*:refs/tags/archive/{f}/*" for f in ("review", "verdict")),
      "+refs/tags/archive/probe/pre-*:refs/tags/archive/probe/pre-*",
      *(f"+refs/heads/{f}/*:refs/remotes/origin/{f}/*" for f in ("review", "verdict")))


def pre(bus):
    rows = []
    for line in g(bus, "for-each-ref", "--format=%(refname) %(objectname) %(objecttype)").splitlines():
        ref, sha, kind = line.split()
        m = re.fullmatch(r"refs/(?:remotes/origin|tags/archive)/(probe/pre-.+)", ref)
        if m:
            rows.append(f"{g(bus, 'rev-parse', sha + '^{commit}').strip() if kind == 'tag' else sha}\trefs/heads/{m[1]}")
    found, unread = bb.read_verdicts(bus, "\n".join(sorted(set(rows))))
    from datetime import datetime, timezone
    at = lambda v: datetime.fromtimestamp(v.when, timezone.utc)
    return [(v, at(v)) for v in found if FROM <= at(v) <= UNTIL], unread, len(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bus", type=Path, required=True); ap.add_argument("--snapshot", type=Path, required=True)
    ap.add_argument("--fetch", action="store_true"); a = ap.parse_args()
    if a.fetch:
        fetch(a.bus)
    P, unread, nrefs = pre(a.bus)
    counted = {}
    for l in a.snapshot.read_text().splitlines():
        r = json.loads(l)
        if r["key"].startswith("p:"):
            for c in r["comments"] + r["reviews"]:
                m = re.match(r"Fix review:\s+blocked\s+([0-9a-f]{40})", (c["body"] or "").strip())
                if m: counted[m[1]] = "comment"
    load = lambda repo, real=rs.REAL_CATCH: rs.load(repo, "origin", real)[0]
    bus = load(a.bus)
    inwin = [v for v in bus if FROM <= v["t"] <= UNTIL]
    counted.update({v["head"]: "bus" for v in bus if v["kind"] == "blocked"})
    cls = lambda v: (re.match(r"Fix review:\s+blocked\s+[0-9a-f]{40}\s+([^\s:]+)\s*:", v.line) or [0, "(no class)"])[1]
    rounds = {}
    for v, t in sorted(P, key=lambda x: x[1]):
        if v.word == "blocked": rounds.setdefault((v.sha, cls(v)), (v, t))
    unseen = {k: x for k, x in rounds.items() if k[0] not in counted}
    def landed(sha):
        return subprocess.run(["git", "-C", str(a.bus), "merge-base", "--is-ancestor", sha, BASE], capture_output=True).returncode == 0
    land = {k for k in unseen if landed(k[0])}
    for (sha, c), (v, t) in unseen.items():
        print(f"UNSEEN {t:%m-%dT%H:%M} {v.ref.split('probe/')[1]} {c}{' landed' if (sha, c) in land else ''}")
    n = collections.Counter(c for _, c in unseen)
    print("UNSEEN-CLASSES " + " ".join(f"{k}={x}" for k, x in n.most_common()))
    taught = rs.verdict_classes((ROOT / rs.WAVE_SCRIPT).read_text())
    R = lambda k, v, u: print(f"RESULT {k}={v} {u}")
    R("pre_refs", nrefs, "refs"); R("pre_refs_outside_grammar_or_unread", len(unread), "refs")
    R("pre_merge", sum(v.word == "merge" for v, _ in P), "verdicts")
    R("pre_blocked_rounds", len(rounds), "rounds"); R("unseen_blocked_rounds", len(unseen), "rounds")
    R("unseen_landed", len(land), "rounds")
    late = [k for k, (_, t) in unseen.items() if t > LAST_COUNTED]
    R("unseen_after_last_counted_block", len(late), "rounds")
    R("counted_after_last_counted_block", sum(v["kind"] == "blocked" and v["t"] > LAST_COUNTED for v in inwin), "rounds")
    R("unseen_untaught_class", sum(c not in taught for _, c in unseen), "rounds")
    days = collections.Counter(t.strftime("%m-%d") for _, t in unseen.values())
    print("UNSEEN-DAYS " + " ".join(f"{d}={x}" for d, x in sorted(days.items())))
    # a third home batch_build cannot read either: RESULT.md on a probe/pre-t-* ref
    t_rows = set()
    for ref in g(a.bus, "for-each-ref", "--format=%(refname)").split():
        if "/probe/pre-t-" not in ref: continue
        when_, body = rs.when(g(a.bus, "log", "-1", "--format=%cI", ref).strip()), subprocess.run(["git", "-C", str(a.bus), "show", f"{ref}:RESULT.md"], capture_output=True, text=True).stdout
        m = re.match(r"Fix review:\s+blocked\s+([0-9a-f]{40})", body.strip())
        if m and FROM <= when_ <= UNTIL and m[1] not in counted: t_rows.add(m[1])
    R("unseen_result_md_blocked", len(t_rows), "rounds")
    R("unseen_result_md_landed", sum(map(landed, t_rows)), "rounds")
    # leave-one-out over days
    if len(days) >= 5: R("unseen_drop_largest_day", len(unseen) - max(days.values()), "rounds")
    # perturbation: one unseen round republished on review/<pr>, in a clone that borrows the bus's objects
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as d:
        c = Path(d) / "c"; subprocess.run(["git", "init", "-q", str(c)], check=True)
        (c / ".git/objects/info/alternates").write_text(f"{(a.bus / '.git/objects').resolve()}\n{(a.bus / '.git/objects/info/alternates').read_text()}")
        (sha, word), (v, t) = next(iter(unseen.items()))
        env = {**os.environ, "GIT_COMMITTER_DATE": t.isoformat(), "GIT_AUTHOR_NAME": "x", "GIT_AUTHOR_EMAIL": "x@x", "GIT_COMMITTER_NAME": "x", "GIT_COMMITTER_EMAIL": "x@x"}
        k = g(c, "commit-tree", f"{v.commit}^{{tree}}", "-m", f"verdict: #1 {v.line}", env=env).strip()
        g(c, "update-ref", "refs/remotes/origin/review/1", k)
        heads = {x["head"] for x in load(c) if x["kind"] == "blocked"}
        R("perturbed_unseen_blocked_rounds", sum(k2[0] not in counted and k2[0] not in heads for k2 in unseen), "rounds")
    real = lambda s: sum(v["real"] and FROM <= v["t"] <= UNTIL for v in load(a.bus, s))
    R("bus_blocked", sum(v["kind"] == "blocked" for v in inwin), "verdicts")
    R("bus_real", real(rs.REAL_CATCH), "verdicts"); R("bus_real_with_code_defect", real(rs.REAL_CATCH | {"code-defect"}), "verdicts")
    R("thread_factor", f"{time.process_time() / time.thread_time():.3f}", "ratio")
    R("load1", f"{os.getloadavg()[0]:.2f}", "load"); print("RESULT swapins=0 (counts only)")


main()
