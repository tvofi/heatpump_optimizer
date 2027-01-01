#!/usr/bin/env python3
"""round_metrics.py's run and job fetch over a CLOSED round's window (a driver, never an enumerator).

Usage: python3 -I dev/audit/rounds/round13/evaluation/produce_closed.py <produced dir> list|mainjobs|failjobs|alljobs
`round_metrics.py produce` starts at the newest v*.0.0 tag; after a round's closeout stamp that is the round's own tag, and
it writes empty run files. This calls that file's own _list_runs and _fetch_jobs from v11.0.0's commit time, into the directory
`produce` already filled (merges.tsv, roster.json, ...), so that `round_metrics.py report --round 12` reads round 12's runs.
`list` writes ci_runs.json and runs.json; `mainjobs` fetches main's push runs' job listings, `failjobs` those of every run that
concluded failure, `alljobs` those of every run that concluded. GET only. Run from the repository root.
"""
import sys, json, subprocess, pathlib
sys.path.insert(0,'tools/audit/seat'); sys.path.insert(0,'tools/ci')
import round_metrics as rm, ghapi
d=pathlib.Path(sys.argv[1]); mode=sys.argv[2]
since=rm.epoch(subprocess.check_output(['git','log','-1','--format=%cI','v11.0.0']).decode().strip())
if mode=='list':
    listed,notes=rm._list_runs('tvofi/heatpump_optimizer',since,ghapi.paginate)
    json.dump(listed,open(d/'listed_raw.json','w'))
    narrow=[{"id":r["id"],"t":r["created_at"],"c":r["conclusion"],"attempt":r["run_attempt"]} for r in listed]
    ci=[{**x,"head_sha":r.get("head_sha"),"event":r.get("event"),"head_branch":r.get("head_branch"),"pr":next((q.get("number") for q in r.get("pull_requests") or []),None),"title":r.get("display_title")} for x,r in zip(narrow,listed)]
    main=[x for x,r in zip(narrow,listed) if r["event"]=="push" and r["head_branch"]=="main"]
    rm.write(d/'ci_runs.json',json.dumps(ci)); rm.write(d/'runs.json',json.dumps(main))
    print(len(ci),len(main),notes)
else:
    ci=json.load(open(d/'ci_runs.json')); main=json.load(open(d/'runs.json'))
    sub=main if mode=='mainjobs' else [r for r in ci if r['c'] in ('failure','success','timed_out')] if mode=='alljobs' else [r for r in ci if r['c']=='failure']
    print(len(sub), rm._fetch_jobs(d,'tvofi/heatpump_optimizer',sub,main,ghapi.paginate))
