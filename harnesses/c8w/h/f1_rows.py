# beat_jobs.py.md lists the rows of beatd.jobs.json: count table rows the page never names.
import json,sys
rows=[j['name'] for j in json.load(open('tools/audit/seat/beatd.jobs.json'))['jobs']]
doc=open('tools/audit/seat/instruments/beat_jobs.py.md').read()
only=sys.argv[1:]  # optional subset (null control)
rows=[r for r in rows if not only or r in only]
miss=[r for r in rows if '`'+r+'`' not in doc]
print(f"ROWS={len(rows)} MISSING={len(miss)} {' '.join(miss)}")
