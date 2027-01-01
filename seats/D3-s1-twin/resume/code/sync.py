#!/usr/bin/env python3
"""Exchange rows between the two test machines: each gets the other's new ones, line by line, once.
A row with the field `machine` was made on the second machine."""
import json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENDS = {"": ("@FIRSTHOST@", "@ROOT@/work/"), "second": ("@SECONDHOST@", "@SECOND@/work/")}
PUT = ("import os,sys\nfd=os.open(sys.argv[1],os.O_WRONLY|os.O_APPEND|os.O_CREAT,0o644)\n"
       "for l in sys.stdin.buffer:\n    os.write(fd,l)\n")


def lines(cls, name):
    host, d = ENDS[cls]
    r = subprocess.run(["ssh", host, f"cat {d}{name} 2>/dev/null"], capture_output=True, text=True)
    if r.returncode not in (0, 1):
        raise SystemExit(f"{cls or 'first'}: {r.stderr[-200:]}")
    return [l for l in r.stdout.split("\n")[:-1] if l]


def main():
    for name in ("rows.jsonl", "null.jsonl"):
        have = {c: lines(c, name) for c in ENDS}
        for to, frm in (("", "second"), ("second", "")):
            known = set(have[to])
            new = [l for l in have[frm] if l not in known and (json.loads(l).get("machine", "") == frm)]
            if new:
                host, d = ENDS[to]
                subprocess.run(["ssh", host, f"python3 -c '{PUT}' {d}{name}"], check=True,
                               input="".join(l + "\n" for l in new), text=True)
            print(name, "to", to or "first", len(new))


if __name__ == "__main__":
    main()
