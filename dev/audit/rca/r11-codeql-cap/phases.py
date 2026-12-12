#!/usr/bin/env python3
"""Phase timings of one or more CodeQL `Analyze (python)` job logs.

Usage: python3 -I phases.py LOG...
A log is `gh api --allow-escape-sequences repos/<repo>/actions/jobs/<id>/logs`.

Per log: job start, features.py extraction seconds, the extractor's whole
span (first to last `Extracted file`), run-queries start, the number of
`[k/52 ...] Evaluation done` lines and the minute of the 6th and the last,
and how the job ended (`canceled` or the last line), all in minutes from the
job's first line.
"""
import re
import sys
from datetime import datetime

TS = re.compile(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)\.\d+Z ")
EXTRACTED = re.compile(r"Extracted file (\S+) in (\d+)ms")
DONE = re.compile(r"\[(\d+)/(\d+) eval [^\]]*\] Evaluation done")


def ts(line):
    m = TS.match(line)
    return datetime.fromisoformat(m.group(1)) if m else None


def phases(path):
    first = last = None
    feat_ms = None
    ext_first = ext_last = None
    rq = None
    done = []
    canceled = None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            t = ts(line)
            if t is None:
                continue
            first = first or t
            last = t
            m = EXTRACTED.search(line)
            if m:
                ext_first = ext_first or t
                ext_last = t
                if m.group(1).endswith("/tests/features.py"):
                    feat_ms = int(m.group(2))
            if rq is None and "codeql database run-queries" in line:
                rq = t
            m = DONE.search(line)
            if m:
                done.append((int(m.group(1)), int(m.group(2)), t))
            if "The operation was canceled" in line:
                canceled = t

    def mins(t):
        return "-" if t is None else f"{(t - first).total_seconds() / 60:.1f}"

    sixth = next((t for k, _, t in done if k == 6), None)
    total = done[0][1] if done else 0
    return {
        "log": path.rsplit("/", 1)[-1],
        "start": first.isoformat(),
        "features_s": "-" if feat_ms is None else f"{feat_ms / 1000:.0f}",
        "extract_min": "-" if ext_first is None else f"{(ext_last - ext_first).total_seconds() / 60:.1f}",
        "queries_at_min": mins(rq),
        "done": f"{len(done)}/{total}",
        "q6_at_min": mins(sixth),
        "last_done_at_min": mins(done[-1][2] if done else None),
        "end": ("canceled@" + mins(canceled)) if canceled else ("end@" + mins(last)),
    }


def main(argv):
    rows = [phases(p) for p in argv]
    keys = list(rows[0])
    print("\t".join(keys))
    for r in rows:
        print("\t".join(r[k] for k in keys))


if __name__ == "__main__":
    main(sys.argv[1:])
