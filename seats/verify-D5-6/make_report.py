#!/usr/bin/env python3
"""Builds REPORT.md and REPORT.json from v1/, v2_a.out, v2_b.out, bare_units.out and the judgements below. Run: python3 make_report.py"""
import json,re,collections
from pathlib import Path
V=Path(__file__).parent; F=json.load(open(Path.home()/'FINDINGS.json'))
v2={m[1]:(m[2],m[3]) for f in('v2_a.out','v2_b.out') for l in open(V/f) if (m:=re.match(r'RESULT D5-s6-(\d+) contradicted=(\S+) :: (.*)',l))}
base=(V/'v1/ct_base.txt').read_text(); fix=(V/'v1/ct_fix.txt').read_text(); mech=(V/'v1/mech_base.txt').read_text()
b=collections.Counter(l.split()[0] for l in open(V/'bare_units.out') if ' | ' in l); top,tn=b.most_common(1)[0]
M={'39':('bare_carry_units','bare'),'40':('restated_units','restated'),'41':('dead_string_paths','strings'),'42':('false_reason_strings','reasons')}
v2['39']=('82',f'of the 106 listed units 24 cite a token that the same file binds to a group id, issue or decision elsewhere, so a reader of that code can resolve it; 82 cannot; leave-one-out: without {top} ({tn} units) 106 becomes {106-tn}')
N={
'01':'The landed() docstring itself says "brief or carries", so only the self-test comment is incomplete; the omission of rca is real.',
'04':'Both callers call scheduled_target next, which does refuse the orphan anchor, so no wrong target is ever used. The docstring still places the refusal in the wrong function.',
'05':'Tried to rescue each unit. Two train pids but three batches by the reader\'s own rows. PREFIX_RE/VERDICT_RE are imported, the ref patterns are not. The rule stands in the module docstring, but on the last line of neither the docstring nor the file.',
'11':'The keep for a young tip errs on the safe side. For the topic plan, the code comment above the check says that only code refs are content-checked, so the code is deliberate and the docstring is wrong.',
'13':'Two of the three units describe the fault the harness was built to hunt, and it may be pointed at an old script, so they are stale rather than invented. Written in the present tense of today\'s scripts, they are false.',
'17':'roster_lib.carry_receivable states the true rule ("a brief does not count").',
'18':'Consequence beyond the comment: for `append-carry G @file` a carry that did not land is reported with no FAILED word, and the op counts as done. The repair belongs in the code rather than in the docstring. The inline-text path does print FAILED. The fallback that the third unit\'s fixture shows comes from a stub editor without batch_edit, not from the unparsable line.',
'19':'The size guard in roster_sync says PlanError elsewhere in the same file, so the file contradicts itself.',
'26':'Ran the real script over throwaway directories: it removed an orphan seat in which a live process was standing. The arm is bounded (unregistered, untouched for 2 h, merged or without a readable HEAD), and it checks only for registered worktrees beneath. The repair belongs in the code (ask cwd_free there), not in the comment. Two of the three units state this one fact.',
'32':'The module docstring states the true behaviour, so the file contradicts itself.',
'34':'The callers receive both sweeps\' posts.',
'37':'The code discloses less than the docstring says, so nothing leaks.',
'38':'Raw HTML with a third-party source does push an error, so half of the sentence is true.',
'42':'In gh_read.py the only call is the self-test\'s `git --version`; in session_yield.py production code runs `git ls-files`. Neither pushes, so the two dispositions stand and only the reasons are false.',
'40':'The comment words all stand in the check beneath. Only three hand-picked units are tested.',
'41':'The path is printed in a pull-request body, where a reader meets it.',
'15':'REFUTED. The sentence "No branch read, no command: a guessed branch would send a fixer to push the wrong one" says what happens when no branch was read. Executed with branch None the function returns the empty string, which is that sentence. With a branch it returns "the push that names it", which is the docstring\'s first sentence. The finder read the conditional as an unconditional promise of no command.',
'36':'REFUTED. ledger_merge.self_test loads the module by path (_load_arm) and runs its self_test once; a planted failing arm turns the self-test red. The finder patched sys.modules\' d6_register, a different module object from the one _load_arm executes, so its zero is an artefact of the patch.',
'39':'WEAKENED to 82. Criterion C5 lets a term be defined "in the code it sits on"; the finder\'s rule looks only inside the unit. All 39 distinct P numbers of these units also occur in dev/programme/triage or the rosters, which no unit names, so a search of the tree finds them. Most of the references are provenance beside a self-contained sentence, so a reader loses the source, not the meaning.'}
W={'15':'refute','36':'refute','39':'weaken'}
out=[];md=['# verify-D5-6: 42 findings of D5-s6','',
'V1: `comment_truth.py` and `mechanical.py` re-run as their headers say: every count equals the finder\'s, `--fix` takes each to 0, and the 8 null controls give 0 contradicted. thread_factor 1.000; load1 1.76 and 3.89, counts only, so contention does not matter. `mechanical.py` ran with --repo on a scratch git copy of the tree, which is no repository itself.',
'','Attack on the perturbation, common to 01-38: `--fix` strikes the finder\'s own regex from its own copy of the text, so it must reach 0 whatever the code does. It proves nothing of the code side. That side rests on V2, whose probes have a null arm wherever one exists.','',
'V2: `v2_a.py`, `v2_b.py`, `bare_units.py`, outputs beside them in `*.out`.','']
for f in F:
    i=f['id'][-2:]; val,ans=v2[i]; vote=W.get(i,'verify')
    if i in M: k=M[i][0]; rep=re.search(rf'RESULT {k}=(\d+)',mech)[1]; after=re.search(rf'RESULT {k}=(\d+)',(V/f'v1/mech_fix_{M[i][1]}.txt').read_text())[1]
    else: k=re.escape(f['files'][0]); rep=re.search(rf'false_units\[{k}\]=(\d+)',base)[1]; after=re.search(rf'false_units\[{k}\]=(\d+)',fix)[1]
    rule={'39':'yes for the regex over every unit of the seat, but it over-includes the 24 resolvable units','40':'no: the three units are a fixed list in the harness','41':'no: it reads record_row.py only','42':'yes, for the reasons worded "the module runs no git/subprocess"'}.get(i,'no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration')
    cls={'39':'N-comment-style (C5)','40':'N-comment-style is nearest (its mechanism is readability; this is C3 restatement)'}.get(i,'I5 (docs or comments drift stale against the code), not the finder\'s N-comment-style, whose mechanism is sentence length')
    if vote=='refute': cls='none: no fault; the claim would have been '+cls
    md_='units of the seat citing a bare carry or P number whose token the same file nowhere binds to a group, issue or decision' if i=='39' else 'comment or string assertions of the named units that an executed probe of the code contradicts'
    att=('Refute-first: looked for a reading under which the sentence is true. '+N.get(i,'None found: the executed probe contradicts the sentence and the null arm behaves as the code says.')+' No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.')
    if vote=='refute': att=att.replace('a developer tool; a developer reading it is misled','and no developer is misled')
    r=dict(id=f['id'],vote=vote,severity='none' if vote=='refute' else 'low',value=int(val),metric_definition=md_,method=f'V1 finder harness with --fix and controls; V2 own probe: {ans}',attacks=att,reproduced=f'{rep} (finder {f["evidence"]["value"]}); perturbed {after}',independent_value=int(val),reachable='not in Home Assistant: the file is a development tool that the integration never loads, so no tests/hastub symbol is involved; reached by whoever reads or runs the tool',**{'class':cls},seam_rule_enumerates=rule)
    out.append(r)
    md+=[f"## {f['id']}: {vote}, {r['severity']}",'',f"- V1: {r['reproduced']}",f"- V2: {val}. {ans}",f"- Attacks: {att}",f"- Metric: {md_}",f"- Class: {cls}. Seam rule: {rule}",'']
md+=['# Ledger sample: D5-s6','','30 rows of verdict `true` drawn with seed 13 by `sample.py`, read beside their code with `sample_show.py`. **False: 1 of 30. Unsupported: 0 of 30** (miss rate 3.3 %).','',
'The false row is 25, `carry_audit.py#eeb1bfb8e1` (line 1966). It says the fixture items "are" P308\'s four, P293\'s class A and C, P329\'s #3005 and #3013, CARRY 5\'s four of #2683 and the "None." of #2955. With the sizes the triage files give (`s6-batch74.md`, `s6-batch64.md`: class A 4, class C 1) that is 4+4+1+2+4+1 = 16 items; the fixture file holds 17. The one left out is `a7dc6fe0` (#2997). Row 21 was checked by running `measure_prefill_corpus.py`.','',
'The `true` rows drawn rest on an `anchor:` regex that matches a line of code near the comment. That shows the named thing exists, not that the sentence is true.','','```']
import subprocess,sys
s=subprocess.run([sys.executable,str(V/'sample.py')],capture_output=True,text=True).stdout.split('\n')
md+=[('FALSE ' if l.startswith('25 ') else 'true ')+re.sub(r"^(\d+) \['([^']+)', '(\d+)'.*",r'\1 \2 line \3',l) for l in s if re.match(r'\d+ \[',l)]+['```','',
'# Leads (not findings)','','- `carry_audit.py#eeb1bfb8e1`, line 1966 (sampled row 25): the list of fixture items leaves out `a7dc6fe0` (#2997), 16 named of 17.','- `worktree_gc.sh`, orphan-seat arm: removes a seat a live process stands in (measured under D5-s6-26).','- `roster_queue.py`, `append-carry @file`: a carry that did not land is reported without FAILED and counts as done (D5-s6-18).','']
(V/'REPORT.md').write_text('\n'.join(md)); json.dump({'unit':'verify-D5-6','votes':out},open(V/'REPORT.json','w'),indent=1)
print(collections.Counter(r['vote'] for r in out),len(out)); bad=[(r['id'],r['reproduced'],r['value']) for r in out if str(r['value'])!=r['reproduced'].split()[0]]; print('differ',bad)
