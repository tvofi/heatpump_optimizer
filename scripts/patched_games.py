"""patched_games.py GAMES_PATCHED.json GAMES.json: does S3's counter patch close the games? dS with today's weights, each against its own base."""
import json, sys
n, o = (json.load(open(f)) for f in sys.argv[1:3])
for k, v in n.items(): print(f"{k:26} today's counters {o.get(k, {}).get('dS', 0):+8.3f} {o.get(k, {}).get('verdict')}  patched {v.get('dS', 0):+8.3f} {v.get('verdict')}", {a: x for a, x in v.get('moved', {}).items()}, v.get("error", ""))
