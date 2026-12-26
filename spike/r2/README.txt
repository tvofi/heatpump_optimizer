Round 2 spike (never to merge). Run from the root of a checkout at main d8f38327b8 (with commit 853350e6f2 fetched for house2.py):

  python3 <spike/r2>/gen2.py <out>/rows2.json
  python3 <spike/r2>/read2.py <out>/rows2.json
  python3 <spike/r2>/combi_check.py cooling
  python3 <spike/r2>/combi_check.py 4942
  HOUSE2_WORKERS=2 python3 -u <spike/r2>/house2_fast.py <out>/rows2.json <out>/measured.jsonl --idx ...

Notes on measured27.jsonl (captured before two post-run helper fixes committed here):
- read2.py originally returned "not_home" for away_presence_entity whenever present (fixed here to gate on CONF_AWAY_ENABLED).
- house2.py originally checked tot[:12] for the 00:00-09:00 silent window at cycle 2 (07:00 start, spanning to 10:00; fixed here to tot[:8]).
- Houses 130 and 136 exceeded 600 s wall under shared-VM load average 19-20 (not in measured27.jsonl).
