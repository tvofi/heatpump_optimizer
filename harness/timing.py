"""timing.py SCRIPT OUT: seconds of every top-level statement of one plain whole run."""
import sys, json; sys.path.insert(0, "tools/ci"); import blocks as B
path, out = sys.argv[1:3]; S = B.Script(path); R = B.Runner(S); R.run(list(range(len(S.nodes))))
json.dump({"seconds": R.seconds, "rc": R.rc, "ended": len(R.ended), "blocks": len(S.blocks)}, open(out, "w"))
