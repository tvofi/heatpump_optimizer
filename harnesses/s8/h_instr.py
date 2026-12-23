#!/usr/bin/env python3
"""Second by-position method: scan_c_like itself, recompiled to record the start offset of each comment it takes.
usage: h_instr.py ROOT. Also: hashbang lines excluded, and long (>40 word) sentences inside the missed comments."""
import inspect, json, subprocess, sys
from pathlib import Path
root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / "tools/audit")); sys.path.insert(0, str(root / "tests"))
import text_ledger as TL, comment_ratchet as CR
src = inspect.getsource(TL.scan_c_like)
assert src.count("comments.append((line, ") == 2
src = src.replace("comments.append((line, ", "OFF.append(i); comments.append((line, ")
ns = dict(vars(TL)); ns["OFF"] = []; exec(src, ns)
exec(compile("", "", "exec"))
JS = r"""const a=require('/opt/node-tools/node_modules/acorn');const fs=require('fs');const o={};
for(const p of process.argv.slice(1)){const s=fs.readFileSync(p,'utf8');let c;
for(const st of ['module','script']){c=[];try{a.parse(s,{ecmaVersion:'latest',sourceType:st,allowAwaitOutsideFunction:true,allowHashBang:true,onComment:(b,t,x,y)=>c.push([x,y])});break}catch(e){if(st=='script')throw e}}
let cp=0,u=0;const m=new Map();for(const ch of s){m.set(u,cp);u+=ch.length;cp++}m.set(u,cp);o[p]=c.map(([x,y])=>[m.get(x),m.get(y)])}
console.log(JSON.stringify(o))"""
files = sorted(str(f.relative_to(root)) for d in ("tests", "tools", "custom_components") for f in (root / d).rglob("*") if f.suffix in (".js", ".mjs") and f.is_file())
got = json.loads(subprocess.run(["node", "-e", JS, *files], cwd=root, capture_output=True, text=True, check=True).stdout)
T = M = L = 0; scope = 0
for f in files:
    text = (root / f).read_bytes().decode("utf-8")
    cs = [(x, y) for x, y in got[f] if not text.startswith("#!", x)]
    ns["OFF"].clear(); ns["scan_c_like"](text, False); seen = set(ns["OFF"])
    gone = [(x, y) for x, y in cs if x not in seen]
    T += len(cs); M += len(gone)
    if gone:
        # consecutive own-line // comments form one block, as the enumerator groups them
        blocks = []; prev = None
        for x, y in gone:
            ln = text.count("\n", 0, x) + 1; t = text[x:y]
            if blocks and ln == prev + 1 and t.startswith("//") and blocks[-1].startswith("//"): blocks[-1] += "\n" + t
            else: blocks.append(t)
            prev = ln + t.count("\n")
        n = sum(any(len(s.split()) > 40 for p in CR.paragraphs("comment", b) for s in TL.sentences(p)) for b in blocks)
        L += n
        print(f"  {f} comments={len(cs)} missed={len(gone)} missed_blocks={len(blocks)} missed_blocks_over40={n} ratchet_scope={CR.in_scope(f)}")
        if CR.in_scope(f): scope += len(gone)
print(f"files={len(files)} comments={T} missed={M} missed_blocks_over40={L} missed_in_ratchet_scope={scope}")
