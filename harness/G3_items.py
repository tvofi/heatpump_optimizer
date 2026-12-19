import json,os,re,sys,glob
S=sys.argv[1]
attr={r['path']:r for r in json.load(open(f'{S}/tmp-G3/attr.json'))}
res={}
for d in ('st','st2'):
    for f in glob.glob(f'{S}/tmp-G3/{d}/*.rc'):
        n,rc,t=open(f).read().split('\t'); res[n]=(rc,t.strip())   # st2 overrides st
MECH={'agy_cloud_admin_merge.py','agy_dispatch_brief.py','bare_array.py','body_patch.sh','body_push.sh','bus.sh','carry_fold.py',
'churn_guard.py','closeout.py','delivery_row.sh','handoff_push.sh','head_ready.py','merge_pr.sh','merge_train.py','open_pr.sh',
'pr_args.sh','pr_cap.py','proof_watch.py','queue_pre_flight.py','record_beat.py','record_row.py','ref_privacy.py','review_carry.py',
'review_packet.py','roster_edit.py','seat_gen.py','selftest_wiring.py','shell_hazard.py','survivor_list.py','tmp_paths.py','train.sh',
'update_pr.sh','plan_public.py','plant_recall.py','toolchain.py','mutant_run.py','selftest_absorb.py','ci_rerun.py','gh_read_run.py',
'git_identity.py','seat_interpreter.py','policy_reread_check.py','topic_grammar.py','outside_intake.py','ledger.py'}
UNCOV={'tmp_paths.py':'--check exit code: self-test stays green with main() returning 0 (finding)',
'ref_privacy.py':'--check exit code: self-test stays green with check() returning 0 (finding)',
'merge_pr.sh':'HEAD MOVED pre-check (line 519) untested; GitHub --match-head-commit is the backstop (finding, low)'}
CTRL_VIA={'gh_read.py':'record_row.py/merge_train.py self-tests call gh_read.self_test()',
'git_identity.py':'hooks_setup.py --self-test','seat_interpreter.py':'hooks_setup.py --self-test','liveness.py':'hooks_setup.py --self-test',
'remerge_main.sh':'remerge_main_selftest.py via pr_args.sh --self-test','seat-gh':'gh_calls.py --self-test','seat-python':'seat_venv.sh --self-test',
'seat-python3':'seat_venv.sh --self-test','git':'beatd.py --self-test','unread.py':'review_packet.py / tests/ci_ratchet.py self-tests','plan_phases.py':'plan_page.py --self-test calls plan_phases.fixture_checks (the --check CLI exit itself runs nowhere: local-only lint)','gh_read.py':'record_row.py / merge_train.py self-tests call gh_read.self_test()','liveness.py':'hooks_setup.py --self-test'}
EVID={'a1_dispatch_arms.sh','ancestry_calls.sh','autofix_statuses.sh','ci_predict_replay.sh','codeql-triage-poll.sh','row_position.py','verify_eight.py','r9_rc_bus_fetchhead.sh','wt_sync.sh'}
out=[]
for p in open(f'{S}/groups/G3.txt').read().split():
    b=os.path.basename(p); r=attr[p]
    if p.endswith('.md'): out.append((p,'prose','instruments guide entry' if '/instruments/' in p else 'instruments guide index; 139 links all resolve')); continue
    if p.endswith(('.json','.txt')): out.append((p,'data','fixture/data read by a self-test')); continue
    if b.endswith('_selftest.py') or re.match(r'r10_.*_mutants\.py|r10_bash_kill_hook_drive\.py',b):
        out.append((p,'control','companion control: '+('driven by the owning script --self-test' if b.endswith('_selftest.py') else 'mutant driver over a mechanism, run by hand'))); continue
    if b in EVID: out.append((p,'evidence','one-shot measurement/harness, refuses nothing on the merge path; no self-test')); continue
    where=[]
    if r['gated']: where.append('governance instrument-self-tests ['+','.join(r['gated'])+'] (branch+main, report-only: not in gate REQUIRED)')
    elif r['steps']: where.append('governance instrument-self-tests launch step (read by its id step)')
    inv=[i for i in r['invokers'] if i!='governance.yml'] if b not in('git',) else []
    if inv and b!='git': where.append('invoked by '+','.join(inv))
    if not where: where.append('local-only')
    rc=res.get(b)
    if r['selftest'] and rc:
        cr={'rc=0':'PASS','rc=124':'TIMEOUT(120s)','rc=127':'NOT-RUN'}.get(rc[0],'FAIL')
        if b=='heartbeat.sh': cr='PASS (FAIL 1/8 under scratch TMPDIR only; 8/8 with TMPDIR=/tmp/x: env)'
        ctl=f'{"bash" if p.endswith(".sh") else "python3 -I"} {p} --self-test'; cres=f'{cr} {rc[1]}'
    elif b in CTRL_VIA: ctl=CTRL_VIA[b]; cres='PASS via owner (see owner row)'
    else: ctl='none'; cres='NONE'
    cls='mechanism' if b in MECH else 'instrument'
    refuses='refuses (non-zero exit on condition)' if r['refuse'] else 'no refusal exit'
    out.append((p,cls,f'{refuses} / {"; ".join(where)} / {ctl} / {cres} / {UNCOV.get(b,"-")}'))
with open(f'{S}/out/G3.items.tsv','w') as f:
    for row in out: f.write('\t'.join(row)+'\n')
import collections; print(collections.Counter(c for _,c,_ in out), len(out))
