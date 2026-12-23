#!/usr/bin/env python3
"""D5-s8-10, the verifier's own read-back: comments no D5 unit covers, counted by position.

metric: each comment acorn reports has five body characters replaced in place by a unique tag of the
        same length, never a quote, backslash, slash, star or newline (they steer the scanner) (comments too short to tag are counted apart); a comment is skipped when no unit
        text of text_ledger.units_of(path, tagged, "D5") holds its tag. Text matching is not used, so two
        equal comments cannot cover for each other.
usage: skipped_by_position.py <export root>   (acorn from NODE_PATH=/opt/node-tools/node_modules)
"""
import json, os, subprocess, sys
from pathlib import Path
root = Path(sys.argv[1]); sys.path.insert(0, str(root / "tools/audit"))
import text_ledger as TL
JS = """const a=require('acorn');const s=require('fs').readFileSync(process.argv[1],'utf8');const c=[];
a.parse(s,{ecmaVersion:'latest',sourceType:'module',allowHashBang:true,allowReturnOutsideFunction:true,
allowAwaitOutsideFunction:true,onComment:(b,t,x,y)=>c.push([b,x,y])});console.log(JSON.stringify(c))"""
A = "0123456789abcdefghijklmnopqrstuvwxyz"
total = 0
for p in sorted(list(root.glob("tests/*.mjs")) + list(root.glob("custom_components/heatpump_optimizer/www/*.js"))):
    r = subprocess.run(["node", "-e", JS, str(p)], capture_output=True, text=True,
                       env={**os.environ, "NODE_PATH": "/opt/node-tools/node_modules"})
    if r.returncode:
        print("PARSE-FAIL", p.name, r.stderr.strip().splitlines()[-1][:100]); continue
    units16 = p.read_text(encoding="utf-8").encode("utf-16-le")
    buf = bytearray(units16); tags = []; short = 0
    for i, (block, x, y) in enumerate(json.loads(r.stdout)):
        room = units16[2 * (x + 2):2 * (y - (2 if block else 0))].decode("utf-16-le")
        at = next((k for k in range(len(room) - 4) if not set(room[k:k + 5]) & set("'\"`\\\n*/")), None)
        if at is None:
            short += 1; continue
        tag = "\u00a7" + A[i // 46656 % 36] + A[i // 1296 % 36] + A[i // 36 % 36] + A[i % 36]
        buf[2 * (x + 2 + at):2 * (x + 7 + at)] = tag.encode("utf-16-le"); tags.append(tag)
    held = "\n".join(u[3] for u in TL.units_of("x" + p.suffix, buf.decode("utf-16-le"), "D5"))
    miss = sum(t not in held for t in tags); total += miss
    print(f"RESULT {p.name} tagged={len(tags)} untaggable={short} skipped={miss}")
print(f"RESULT skipped_total={total}")
