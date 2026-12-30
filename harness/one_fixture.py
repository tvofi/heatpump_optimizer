"""Capture one golden scenario. one_fixture.py TREE FIXTURE OUT; run with cwd=TREE."""
import json, sys
root, name, out = sys.argv[1:]
sys.path[:0] = [root + "/tests", root + "/tests/hastub", root + "/custom_components"]
import golden
json.dump(golden.capture(name, golden.SCENARIOS[name]), open(out, "w"), indent=1, sort_keys=True)
