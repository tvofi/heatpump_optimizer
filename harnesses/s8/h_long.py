#!/usr/bin/env python3
"""Units (comment block or docstring) holding a sentence over 40 words, with this seat's own reader and splitter.
usage: h_long.py ROOT. Reader: tokenize+ast (.py), acorn comments (.mjs), own-line/trailing # (.sh).
Split: blank line, list item, rule line, lines indented 4+ past the margin (code, dropped); then [.!?] + space + capital/quote/backtick.
Words: whitespace tokens holding a letter or digit."""
import ast, io, json, re, subprocess, sys, tokenize
from pathlib import Path
root = Path(sys.argv[1]).resolve()
FILES = "assistant.py card.mjs card_browser.mjs card_drift.mjs class_ratchet.py closure.py config_flow_steps.py derive_closures.sh doc_claims.py mutation_table.py run.sh".split()
def blocks(rows):  # rows: (line, own_line, text)
    out, prev = [], None
    for ln, own, t in rows:
        if own and prev == ln - 1 and out: out[-1].append(t)
        else: out.append([t])
        prev = ln if own else None
    return out
def units(p):
    s = p.read_text(encoding="utf-8")
    if p.suffix == ".py":
        rows = [(t.start[0], not t.line[:t.start[1]].strip(), t.string.lstrip("#:")) for t in tokenize.generate_tokens(io.StringIO(s).readline) if t.type == tokenize.COMMENT and not t.string.startswith("#!")]
        docs = [ast.get_docstring(n) for n in ast.walk(ast.parse(s)) if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))]
        return blocks(rows) + [d.split("\n") for d in docs if d]
    if p.suffix == ".sh":
        rows = []
        for n, l in enumerate(s.split("\n"), 1):
            m = re.match(r"\s*#(?!!)(.*)", l)
            if m: rows.append((n, True, m.group(1)))
        return blocks(rows)
    js = r"""const a=require('/opt/node-tools/node_modules/acorn');const s=require('fs').readFileSync(process.argv[1],'utf8');const c=[];
a.parse(s,{ecmaVersion:'latest',sourceType:'module',allowHashBang:true,locations:true,onComment:(b,t,x,y,l)=>{if(x==0&&s.startsWith('#!'))return;const h=s.slice(s.lastIndexOf('\n',x-1)+1,x);c.push([l.line,!b&&!h.trim(),b,t])}});console.log(JSON.stringify(c))"""
    out, prev = [], None
    for ln, own, block, t in json.loads(subprocess.run(["node", "-e", js, str(p)], capture_output=True, text=True, check=True).stdout):
        lines = [re.sub(r"^\s*\*(?!\*)", "", x) for x in t.split("\n")] if block else [t]
        if own and prev == ln - 1 and out: out[-1] += lines
        else: out.append(lines)
        prev = ln if own else None
    return out
def longest(lines):
    paras, cur = [], []
    for l in lines:
        t = l.strip()
        item = re.match(r"([-*+]|\d+[.)])\s", t)
        if not t or re.fullmatch(r"[-=#*~_]{3,}.*|.*[-=]{4,}", t) or len(l) - len(l.lstrip(" ")) >= 5:
            paras.append(cur); cur = []
            continue
        if item: paras.append(cur); cur = []
        cur.append(t)
    paras.append(cur)
    m = 0
    for p in paras:
        for sent in re.split(r"(?<=[.!?])[\"')\]]*\s+(?=[A-Z0-9`*\[(\"'])", " ".join(p)):
            m = max(m, sum(bool(re.search(r"\w", w)) for w in sent.split()))
    return m
tot = 0
for f in FILES:
    us = units(root / "tests" / f); n = sum(longest(u) > 40 for u in us); tot += n
    print(f"{f} units={len(us)} long={n}")
print("total_long", tot)
