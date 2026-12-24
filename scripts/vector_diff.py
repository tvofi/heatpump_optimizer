"""vector_diff.py SCORER_TREE CODE_TREE GAMES.json: this scorer's reading of the tree against the stored PIN vector; prints what differs."""
import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1] + "/tools/audit")
from archscore import vector
a = vector.measure(Path(sys.argv[2])); b = json.load(open(sys.argv[3]))["null_none"]["vector"]
print("differs from the stored PIN vector:", {k: (b[k], a.get(k)) for k in b if k[0] != "_" and b[k] != a.get(k)} or "nothing")
