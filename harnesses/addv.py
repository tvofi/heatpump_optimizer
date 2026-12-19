import json, sys
v = json.load(open(sys.argv[1]))
with open("/tmp/claude-0/-home-user-heatpump-optimizer/e8b4bcd0-a24e-5d82-bd0e-85cb063760b3/scratchpad/out/G2/verdicts.jsonl", "a") as f:
    f.write(json.dumps(v) + "\n")
