import sys, json, re
sys.path.insert(0,'wt/tools/audit')
import text_ledger as tl
us=json.load(open('tmp-c9/units.json'))
BUG={
 22846:("C2","names tools/audit/preflight.sh; untracked, code runs tools/pr/preflight.sh"),
 25461:("C1","docs/HANDOVER.md untracked (C2); 'only pr-contract.yml lists edited' false (ci.yml lists it, pr-contract.yml is workflow_call); 'dispatched from the push step' contradicts code's null control refusing a push-step dispatch"),
 28760:("C1","'~7000-line script'; file is 50330 lines"),
 32409:("C2","docs/delivery/<N>.md; ROW_DIR is dev/programme/delivery"),
 32867:("C1","'the set is three'; code pins two overrides [pr-contract, record]"),
 33446:("C1","record-autofix job '(tests.yml)'; job is nightly.yml's, code reads _NIGHTLY_YML"),
 33610:("C2","write surface docs/delivery/<N>.md; generator writes dev/programme/delivery"),
 33755:("C1","'guarded git add docs/delivery'; nightly.yml stages dev/programme/delivery, next unit says so"),
 35453:("C1","'one of the three overrides'; code pins two"),
 35624:("C1","'every workflow listing edited defines exactly one job, pr-contract'; code pins ci.yml with 13 jobs"),
 37975:("C2","names .claude/workflows/cfr_exclusions.json; untracked, artifact at dev/governance/config/"),
 38893:("C2","dev/programme/carries/carry-201.json untracked"),
 43737:("C2","quotes gate-scoping.md 'every other script runs unleased'; phrase absent, rule names a lease for harness_headers.py too"),
 46322:("C2","tools/audit/briefs/judge.md and .claude/workflows/check-wave-script.mjs untracked (now dev/governance/roles/judge.md, tools/policy/check-wave-script.mjs); 'the round-9 verification pass' absent"),
 49641:("C2","dev/audit/harnesses/r11_confounded_learner_census.py untracked; no harness execs the block"),
}
rows=[];c5=0
for uid,line,kind,t in us:
    if line in BUG:
        c,n=BUG[line]; rows.append(f"{uid}\tfail:{c}\t{n}"); continue
    body=re.sub(r'^\s*#:?\s?','',t,flags=re.M)
    longs=[len(s.split()) for s in tl.sentences(body) if len(s.split())>40]
    if longs:
        c5+=1; rows.append(f"{uid}\tfail:C5\tsentence(s) over 40 words: {','.join(map(str,longs))}")
    elif re.fullmatch(r'(\s*# noqa:[^\n]*\n?)+',t+'\n'):
        rows.append(f"{uid}\tok\tlint pragma")
    else:
        rows.append(f"{uid}\tok\tread; no C1/C2 contradiction found by check or grep")
open('out/c9_ledger.tsv','w').write('\n'.join(rows)+'\n')
print(len(rows), c5, sum(1 for r in rows if 'fail:C1' in r or 'fail:C2' in r))
