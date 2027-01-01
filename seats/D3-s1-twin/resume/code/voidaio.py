"""Appends a `void` row over every forked kill a fork-environment error explains (last row wins)."""
import json, re, sys

sys.path.insert(0, "@ROOT@/bin")
import d3_runner as R

W = "@ROOT@/work/"
last = {}
for r in R.rows_of(W + "rows.jsonl"):
    last[r["site"], r["script"]] = r
sig = re.compile(r"^traceback: (UpdateFailed|ConfigEntryNotReady|RuntimeError|TimeoutExpired)")
bad = [r for r in last.values() if r["method"] == "fork" and r["status"] == "killed" and sig.match(r["check"])]
for r in bad:
    R.append(W + "rows.jsonl", dict(site=r["site"], script=r["script"], status="void",
                                    check="fork artefact possible: " + r["check"][:150], method="void", load=R.load1()))
print("voided", len(bad))
