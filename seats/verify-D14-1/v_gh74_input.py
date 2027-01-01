#!/usr/bin/env python3
"""Finding D14-s1-74, V1. The finder's harness needs an input file that is not in the tree; this rebuilds one from the committed slice.
Run (repo root): python3 $HOME/verify-D14-1/v_gh74_input.py OUT.json ; then analyze_gh_inputs.py --input OUT.json"""
import json,sys
d=json.load(open('dev/audit/rounds/round13/D14/s1/gh_slice.json'));o=d['orphans']
json.dump({'rows':{'N-orphaned-handoff':{'universe':len(o),'examined':len(o),'items':o,'not_reached':[]}}},open(sys.argv[1],'w'))
