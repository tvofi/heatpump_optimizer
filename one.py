"""One case of upd2's set, for <days>. one.py <json> <index> <days> <set>"""
import os, sys, json
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import upd2 as U
store = json.load(open(sys.argv[1])); c = U.SETS[sys.argv[4]][int(sys.argv[2])]
print(U.job((c, int(sys.argv[3]), store.get(repr(c))))[2], flush=True)
