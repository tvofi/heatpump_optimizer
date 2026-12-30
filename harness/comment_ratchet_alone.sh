#!/bin/bash
# the comment ratchet alone, in the tree given: doc_claims.py's own check function
cd "$1"; PYTHONPATH=tests/hastub:tests python3 - <<'P'
import importlib.util,re,sys
src=open("tests/doc_claims.py").read(); i=src.index("def check_comment_length"); j=src.index("\ndef ",i+5)
exec(compile("import sys,subprocess,json,os\nfrom pathlib import Path\nROOT=REPO=REPO_ROOT=Path('.').resolve()\nclass R:\n    section=staticmethod(lambda *a:None)\n    @staticmethod\n    def check(n,ok,d=''): print('ok  ' if ok else 'FAIL',n[:90],'' if ok else d[:300])\n"+src[i:j]+"\ncheck_comment_length()\n","x","exec"))
P
