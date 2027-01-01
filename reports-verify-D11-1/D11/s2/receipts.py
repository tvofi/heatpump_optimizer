#!/usr/bin/env python3
"""Of the merges made while `gate` was not green, how many left the stand-in evidence the owner's ruling rests on.

Rule read: dev/programme/RULINGS.md (2026-12-23): cloud tests stand in when GitHub's run is missing or cancelled; "a
        GitHub check that concluded failure still needs a named cause".
Metrics: unproven = ungated merges (gate_at_merge.py) with no receipt on origin that names the merged head (a ref
        archive/ciproxy/<pr>-<head8>*, probe/ci-<pr>-<head8>, or any receipt whose text holds the head's first 8 hex).
        unnamed = ungated merges with a concluded-failure check at the head, other than `gate` and `tests / nightly-status`,
        whose name (or last segment) appears nowhere in the body, comments or reviews.
Generous on purpose: any receipt naming the head counts, whatever it says; `receipt_pass` counts those stating PASS.
Run:    python3 dev/audit/rounds/round13/D11/s2/receipts.py --prs <dir> --suites <cache.json> --repo <full clone> [--perturb]
--perturb: in memory, drops every receipt -> unproven must rise to the ungated count.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import argparse, glob, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--prs", required=True); a.add_argument("--suites", required=True)
    a.add_argument("--repo", required=True); a.add_argument("--perturb", action="store_true")
    a = a.parse_args()
    git = lambda *x: subprocess.run(["git", "-C", a.repo, *x], capture_output=True, text=True, errors="replace")
    out = subprocess.run([sys.executable, HERE + "/gate_at_merge.py", "--prs", a.prs, "--suites", a.suites, "--repo", a.repo],
                         capture_output=True, text=True, check=True).stdout
    ungated = {int(m[1]): m[2] for m in re.finditer(r"^#(\d+) \S+ by \S+ gate=(.*?) rule=", out, re.M)}
    refs = [l.split() for l in git("ls-remote", "origin").stdout.splitlines()]
    refs = [(s, r) for s, r in refs if re.search(r"ciproxy/|probe/ci-\d", r)]
    for i in range(0, len(refs), 200):
        git("fetch", "-q", "--no-tags", "--depth=1", "origin", *[r for _, r in refs[i:i + 200]])
    text, unread = {}, 0
    for s, r in refs:
        t = git("log", "-1", "--format=%B", s)
        unread += t.returncode != 0
        body = t.stdout
        for f in ("CI-RECEIPT.md", "RESULT.md"):
            body += git("show", f"{s}:{f}").stdout
        text[r] = body
    if a.perturb:
        text = {}
    proven, passed, unproven, unnamed = [], [], [], []
    for n, state in sorted(ungated.items()):
        p = json.load(open(f"{a.prs}/{n}.json"))
        h = p["pr"]["head"][:8]
        hit = [r for r, t in text.items() if h in r or h in t]
        other = [r for r in text if re.search(rf"(?:ciproxy/|probe/ci-){n}-", r)]
        if hit:
            proven.append(n)
            if any(re.search(r"\bPASS", text[r]) for r in hit):
                passed.append(n)
        else:
            unproven.append((n, state, len(other)))
        red = sorted({c["name"] for c in p["checks"] if c["conclusion"] == "failure" and c["done"] <= p["pr"]["merged_at"]}
                     - {"gate", "tests / nightly-status"})
        words = (p["pr"]["body"] or "") + "\n".join(c["body"] or "" for c in p["comments"] + p["reviews"])
        miss = [c for c in red if c not in words and c.split(" / ")[-1] not in words]
        if miss:
            unnamed.append((n, miss))
    for u in unproven:
        print(f"UNPROVEN #{u[0]} gate={u[1]} receipts at other heads={u[2]}")
    for n, m in unnamed:
        print(f"UNNAMED #{n} {m}")
    print(f"RESULT receipts_read={len(text)} count")
    print(f"RESULT receipts_unreadable={unread} count")
    print(f"RESULT ungated={len(ungated)} count")
    print(f"RESULT receipt_at_head={len(proven)} count")
    print(f"RESULT receipt_pass={len(passed)} count")
    print(f"RESULT unproven={len(unproven)} count")
    print(f"RESULT unproven_no_receipt_at_any_head={sum(u[2] == 0 for u in unproven)} count")
    print(f"RESULT unproven_gate_red={sum(u[1] == 'failure' for u in unproven)} count")
    print(f"RESULT unnamed_red={len(unnamed)} count")


if __name__ == "__main__":
    main()
