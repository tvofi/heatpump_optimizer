#!/usr/bin/env python3
"""Comments (acorn, by position) that no D5 unit of text_ledger.units_of contains.
usage: h_pos.py ROOT [tag|replace]
tag: a unique quote-free tag is appended inside each comment (scanner state unchanged).
replace: each comment becomes a marker comment of equal line count (perturbs resync; cross-check only)."""
import json, subprocess, sys
from pathlib import Path
root = Path(sys.argv[1]).resolve(); mode = sys.argv[2] if len(sys.argv) > 2 else "tag"
sys.path.insert(0, str(root / "tools/audit")); import text_ledger as TL
JS = r"""const a=require('/opt/node-tools/node_modules/acorn');const fs=require('fs');const o={};
for(const p of process.argv.slice(1)){const s=fs.readFileSync(p,'utf8');const c=[];let err=null;
for(const st of ['module','script']){c.length=0;try{a.parse(s,{ecmaVersion:'latest',sourceType:st,allowAwaitOutsideFunction:true,allowHashBang:true,allowReturnOutsideFunction:true,
onComment:(b,t,x,y)=>c.push([b,x,y])});err=null;break}catch(e){err=e.message}}
// UTF-16 offsets -> code-point offsets
let cp=0,u=0;const m=new Map();for(const ch of s){m.set(u,cp);u+=ch.length;cp++}m.set(u,cp);
o[p]={err,c:c.map(([b,x,y])=>[b,m.get(x),m.get(y)])}}
console.log(JSON.stringify(o))"""
files = sorted(str(f.relative_to(root)) for d in ("tests", "tools", "custom_components") for f in (root / d).rglob("*") if f.suffix in (".js", ".mjs") and f.is_file())
got = json.loads(subprocess.run(["node", "-e", JS, *files], cwd=root, capture_output=True, text=True, check=True).stdout)
tot = miss = bad = 0; rows = []
for f in files:
    text = (root / f).read_bytes().decode("utf-8"); cs = got[f]["c"]
    if got[f]["err"]: print("PARSE-FAIL", f, got[f]["err"]); bad += 1; continue
    parts, at = [], 0
    for i, (block, x, y) in enumerate(cs):
        tag = f"QZM{i}QZ"; body = text[x:y]
        if mode == "replace":
            new = ("/* " + tag + "\n" * body.count("\n") + " */") if block else "// " + tag
        else:
            new = body[:-2] + " " + tag + " */" if block else body + " " + tag
        parts += [text[at:x], new]; at = y
    parts.append(text[at:])
    held = "\n".join(u[3] for u in TL.units_of(f, "".join(parts), "D5") if u[2] == "comment")
    gone = [i for i in range(len(cs)) if f"QZM{i}QZ" not in held]
    tot += len(cs); miss += len(gone)
    if gone:
        lines = [text.count("\n", 0, cs[i][1]) + 1 for i in gone]
        rows.append((f, len(cs), len(gone), lines[:6], lines))
print(f"mode={mode} files={len(files)} parse_fail={bad} comments={tot} missed={miss} files_with_miss={len(rows)}")
for r in rows: print(f"  {r[0]} comments={r[1]} missed={r[2]} first_lines={r[3]}")
