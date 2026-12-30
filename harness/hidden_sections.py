"""Runs the sections of tests/features_model.py that stand after its crash on main, alone (about 10 s).
  python hidden_sections.py SOURCE_TREE   (cwd: the tree under test; PYTHONPATH=tests/hastub)
Takes the script's own header and its sections '#4929, #4930', '#4926' and 'R12-OWNER-LEARNED-EDITS' unchanged from SOURCE_TREE."""
import sys, re, os
src=open(os.path.join(sys.argv[1],"tests/features_model.py")).read().split("\n")
at=lambda s,n=0: [i for i,l in enumerate(src) if l.startswith(s)][n]
first=at("R.section(")
head=src[:first]
parts=[head,[l for l in src if l.startswith("_CM_TEXT")][:1],["import asyncio as _asyncio","import json as _json","from heatpump_optimizer import thermal_learning as _m8_tl"]]
a=at('R.section("#4929, #4930'); b=at('R.section("R12-OWNER-CIRCULATION-PLANNING')
while src[b-1].startswith(("#","import","from")) : b-=1
c=at('R.section("R12-OWNER-LEARNED-EDITS')
parts+= [src[a:b],src[c:]]
code="\n".join("\n".join(p) for p in parts)
sys.path[:0]=[os.path.abspath("tests"),os.path.abspath("custom_components")]
g={"__name__":"__main__","__file__":os.path.abspath("tests/features_model.py")}
exec(compile(code,"hidden","exec"),g)
