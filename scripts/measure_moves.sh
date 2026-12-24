#!/bin/bash
# measure_moves.sh TREE OUT.json: the scorer's vector of one tree (about a minute)
cd "$1" && python3 -c "
import sys,json;sys.path.insert(0,'tools/audit')
from archscore import vector
from pathlib import Path
json.dump(vector.measure(Path('.')),open(sys.argv[1],'w'),sort_keys=True)" "$2"
