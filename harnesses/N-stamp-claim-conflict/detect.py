#!/usr/bin/env python3
"""D14 detector, class N-stamp-claim-conflict.

Command (from a tree root):
    PYTHONPATH=tests/hastub python3 harnesses/N-stamp-claim-conflict/detect.py --repo .
Property: a release stamp (tools/release/stamp.py rewrite_claims) empties a
claim file and moves `claims-for:`; a branch forked before it, whose base held
claim lines, is refused by the claimnotes merge driver (tests/env_drift.py
run_merge_driver) although no scenario was changed differently on both sides,
so the pull request goes DIRTY and needs a hand resolution.
Count key: seams = 2 claim files x 7 branch/main shapes (below), each driven
through the real rewrite_claims and the real run_merge_driver on temp files;
instance = the driver refuses (exit 1) while the independent per-scenario
oracle (no scenario changed differently by both sides vs the base) says the
merge is decidable; guarded = it resolves and keeps exactly the oracle's
scenarios. The intended refusal (branch edits a base claim the stamp deleted)
is not a seam. Writes only under a tempfile.mkdtemp root. Baseline 20d2f3a9e5.
"""
import argparse, os, re, sys, tempfile
from pathlib import Path

FILES = ("tests/golden/claimed_drift.txt", "tests/golden/card_claimed_drift.txt")


def claim_map(text):
    out = {}
    for line in text.splitlines():
        body = line.split("#", 1)[0].strip()
        if body:
            out.setdefault(body.split()[0], []).append(line.strip())
    return out


def add_claim(text, name, reason):
    return text.rstrip("\n") + f"\n{name}  # {reason}\n"


def drop_claim(text, name):
    return "\n".join(l for l in text.splitlines() if l.split("#", 1)[0].split()[:1] != [name]) + "\n"


def add_maydrift(text, name):
    lines = text.splitlines()
    i = next((k for k, l in enumerate(lines) if l.startswith("# claims-for:")), len(lines) - 1)
    return "\n".join(lines[:i + 1] + [f"# may-drift: {name} -- detector probe"] + lines[i + 1:]) + "\n"


def edit_note(text):
    return "# a branch's own note line, detector probe\n" + text


def oracle(base, ours, theirs):
    b, o, t = claim_map(base), claim_map(ours), claim_map(theirs)
    clash = [k for k in set(b) | set(o) | set(t) if o.get(k) != b.get(k) and t.get(k) != b.get(k) and o.get(k) != t.get(k)]
    if clash:
        return None
    keep = {}
    for k in set(b) | set(o) | set(t):
        v = t.get(k) if (o.get(k) == t.get(k) or o.get(k) == b.get(k)) else o.get(k)
        if v:
            keep[k] = sorted(v)
    return keep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    repo = Path(ap.parse_args().repo).resolve()
    sys.path[:0] = [str(repo / "tests"), str(repo / "tools" / "release")]
    import env_drift, stamp  # the production symbols under test
    version = (repo / "VERSION").read_text().strip()
    parts = version.split(".")
    nxt = ".".join(parts[:-1] + [str(int(parts[-1]) + 1)])
    nxt2 = ".".join(parts[:-1] + [str(int(parts[-1]) + 2)])
    tmp = Path(tempfile.mkdtemp(prefix="d14-stamp-"))
    seams = inst = 0
    for rel in FILES:
        src = repo / rel
        if not src.is_file():
            continue
        base = src.read_text()
        if not claim_map(base):  # the trigger: the fork point held a claim line
            base = add_claim(base, "probe_base_claim", "a merged PR's claim, detector probe")
        stamped = stamp.rewrite_claims(base, nxt, "probe stamp")[0]
        restated = add_claim(stamped, "probe_main_after", "a PR merged after the stamp")
        first = next(iter(claim_map(base)))
        shapes = {
            "branch-adds/main-stamp": (add_claim(base, "probe_branch", "branch claim"), stamped),
            "branch-adds/main-stamp+pr-claim": (add_claim(base, "probe_branch", "branch claim"), restated),
            "branch-adds/main-two-stamps": (add_claim(base, "probe_branch", "branch claim"),
                                            stamp.rewrite_claims(stamped, nxt2, "probe stamp 2")[0]),
            "branch-drops-base/main-stamp": (drop_claim(base, first), stamped),
            "branch-drops-base/main-stamp+pr-claim": (drop_claim(base, first), restated),
            "branch-adds-maydrift/main-stamp": (add_maydrift(base, "probe_md"), stamped),
            "branch-note-only/main-stamp+pr-claim": (edit_note(base), restated),
        }
        for name, (ours, theirs) in shapes.items():
            seams += 1
            want = oracle(base, ours, theirs)
            d = tmp / f"{seams}"
            d.mkdir()
            for k, v in (("O", base), ("A", ours), ("B", theirs)):
                (d / k).write_text(v)
            with open(os.devnull, "w") as null:
                err, sys.stderr = sys.stderr, null
                try:
                    rc = env_drift.run_merge_driver(str(d / "O"), str(d / "A"), str(d / "B"), "7", rel)
                finally:
                    sys.stderr = err
            got = {k: sorted(v) for k, v in claim_map((d / "A").read_text()).items()} if rc == 0 else None
            if want is None:
                st = "not-applicable(true conflict)"
            elif rc != 0:
                st = "instance(refused)"
            elif got != want:
                st = "instance(wrong-merge)"
            else:
                st = "guarded"
            inst += st.startswith("instance")
            print(f"{rel}:1 {name} rc={rc} {st}")
    print(f"RESULT seams={seams} instances={inst}")


if __name__ == "__main__":
    main()
