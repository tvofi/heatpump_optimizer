#!/usr/bin/env python3
"""Read one replay log (marker line + JSON record) and print its figures.

usage: parse.py <log> <rc>   -> prints one JSON object with the figures found.
Keys are searched recursively, so the figures are found wherever the record
nests them. Missing keys are reported as null, never guessed.
"""
import json
import re
import sys

MARK = "<<<replay-json>>>"
WANT = ("cpu_ratio", "loop_cpu_ratio", "ref_ms", "loop_ref_ms")


def find(node, key, path=""):
    """Yield (path, value) for every dict key equal to key."""
    if isinstance(node, dict):
        for k, v in node.items():
            p = f"{path}.{k}" if path else k
            if k == key:
                yield p, v
            yield from find(v, key, p)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from find(v, key, f"{path}[{i}]")


def count_keys(node, pattern, path=""):
    """Names of keys matching pattern (solver/evaluation counters), with values."""
    out = {}
    if isinstance(node, dict):
        for k, v in node.items():
            p = f"{path}.{k}" if path else k
            if re.search(pattern, k, re.I) and isinstance(v, (int, float)):
                out[p] = v
            out.update(count_keys(v, pattern, p))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            out.update(count_keys(v, pattern, f"{path}[{i}]"))
    return out


def main():
    log, rc = sys.argv[1], int(sys.argv[2])
    text = open(log, encoding="utf-8", errors="replace").read()
    rec = None
    for line in text.splitlines():
        if line.startswith(MARK):
            rec = json.loads(line[len(MARK):])
    res = {"rc": rc, "record": rec is not None}
    if rec is None:
        res.update({k: None for k in WANT})
        res["solver_counters"] = {}
        print(json.dumps(res))
        return
    for k in WANT:
        hits = list(find(rec, k))
        res[k] = hits[0][1] if hits else None
        res[k + "_path"] = hits[0][0] if hits else None
    res["solver_counters"] = count_keys(rec, r"solve|evaluat|optimi[sz]e_?calls|n_calls|calls$")
    print(json.dumps(res))


if __name__ == "__main__":
    main()
