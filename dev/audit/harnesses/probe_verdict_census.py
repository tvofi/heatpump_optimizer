#!/usr/bin/env python3
"""Every review verdict that sits only on a probe ref, and whether a review packet finds it.

    python3 dev/audit/harnesses/probe_verdict_census.py --seat-dir DIR [--max N]

Run in a clone whose `origin` is the repository. The set is a rule's output:
every `refs/heads/probe/rev-<pr>-<nonce>` ref `git ls-remote origin` lists
(cloud_relay.sh's review probe, carrying `verdict.md`) whose first line,
parsed by `proof_watch.parse_verdict`, names a head that no commit of
`verdict/<pr>` names in its VERDICT.md. For each (pr, head) of that set (the
first N with `--max`), `previous_verdict(pr, head)` of the `review_packet.py`
under DIR is called: a None renders a later round's packet `full` though a
verdict on that head exists (R11-CARRY-MACHINERY-CHECK carry 4).

Null control, printed on the same run: the newest head each `verdict/<pr>`
tip names, which every copy of `previous_verdict` must find.

Prints one `probe-only: pr P head H found|MISSED` line per member and
RESULT lines: probe_refs, probe_only, found, missed, verdict_ref_found,
verdict_ref_missed. Exit 0 always: an enumerator, not a gate.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from collections import defaultdict


def git(*a: str) -> str:
    return subprocess.run(["git", *a], capture_output=True, text=True).stdout


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seat-dir", required=True)
    ap.add_argument("--max", type=int, default=0)
    a = ap.parse_args()
    sys.path.insert(0, a.seat_dir)
    import proof_watch
    import review_packet

    probes, verdicts = defaultdict(list), {}
    for ln in git("ls-remote", "origin", "refs/heads/probe/rev-*", "refs/heads/verdict/*").splitlines():
        sha, ref = ln.split("\t")
        m = re.fullmatch(r"refs/heads/probe/rev-(\d+)-[0-9a-f]+", ref)
        if m:
            probes[int(m.group(1))].append(sha)
        m = re.fullmatch(r"refs/heads/verdict/(\d+)", ref)
        if m:
            verdicts[int(m.group(1))] = sha
    shas = sorted({s for v in probes.values() for s in v} | set(verdicts.values()))
    for i in range(0, len(shas), 200):
        subprocess.run(["git", "fetch", "-q", "origin", *shas[i:i + 200]], capture_output=True)

    def head_of(text: str) -> "str | None":
        v = proof_watch.parse_verdict(text.splitlines()[0]) if text.strip() else None
        return v[1] if v else None

    named = {pr: [head_of(git("show", f"{c}:VERDICT.md")) for c in git("log", "--format=%H", tip).split()]
             for pr, tip in verdicts.items()}
    members = sorted({(pr, h) for pr, ss in probes.items() for s in ss
                      if (h := head_of(git("show", f"{s}:verdict.md"))) and h not in named.get(pr, ())})
    sample = members[:a.max] if a.max else members
    found = 0
    for pr, h in sample:
        hit = review_packet.previous_verdict(pr, h) is not None
        found += hit
        print(f"probe-only: pr {pr} head {h} {'found' if hit else 'MISSED'}")
    controls = [(pr, next(h for h in hs if h)) for pr, hs in sorted(named.items()) if any(hs)]
    controls = controls[:len(sample)] if a.max else controls
    ctl_found = sum(review_packet.previous_verdict(pr, h) is not None for pr, h in controls)
    print(f"RESULT probe_refs={sum(map(len, probes.values()))}")
    print(f"RESULT probe_only={len(members)}")
    print(f"RESULT found={found}")
    print(f"RESULT missed={len(sample) - found}")
    print(f"RESULT verdict_ref_found={ctl_found}")
    print(f"RESULT verdict_ref_missed={len(controls) - ctl_found}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
