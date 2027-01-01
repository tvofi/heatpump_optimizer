"""Adds part 2 (link retry, C3/C4 pass) to REPORT.json and REPORT.md as part 1 left them. Runs once: it stops when D5-s1-53 is there."""
import json, sys
from pathlib import Path
H = Path(__file__).resolve().parent; RD = 'dev/audit/rounds/round13/D5/s1/'
R = json.loads((H/'REPORT.json').read_text()); M = (H/'REPORT.md').read_text()
if any(f['id'] == 'D5-s1-53' for f in R['findings']): sys.exit('already added')
J = json.loads((H/'concise_judged.json').read_text())
CMD = 'PYTHONPATH=tests/hastub REPO=<git checkout> python3 ' + RD + 'concise.py'
def finding(i, n, title, claim, mech, pert, obs, metric, prop, fix):
    us = sorted(u for u, v in J.items() if v.get(n) == 'fail')
    return dict(id=i, scope='D5-s1', step='D5.M4', title=title, severity='low', claim=claim, mechanism=mech + ' Units: ' + ', '.join(us) + '.',
      evidence=dict(command=CMD, harness_path=RD+'concise.py', value=len(us), unit='units', baseline_sha=R['baseline_sha'],
        machine='4-core Linux x86_64 cloud container', cpu_or_wall='count', contention_note='a count, immune to load', tolerance='0', load1=0.2, thread_factor=1.0),
      instrumented_symbol='tools/audit/text_ledger.py:enumerate_units', perturbation=dict(change=pert, expected_direction='down', observed_value=obs),
      metric_definition=metric, phenomenon_property=prop, seam_rule=f"{CMD} --list, the rows asking {n}, read against concise_judged.json",
      stop_rule_class='hygiene', class_guess='N-comment-style', files=sorted({u.split('#')[0] for u in us}), proposed_fix_scope=fix)
new = [
 finding('D5-s1-53','c3','10 comment units in 3 files only restate the statement they sit on (C3)',
  '10 of 4313 comment units state nothing the identifiers of their own statement do not already say.',
  'Eight are one-line docstrings of optimizer.py (n_steps "Number of optimization steps.", dt_hours "Time step in hours.", OptimizationConfig "Configuration for the optimizer."), one is env_drift._inside, one a comment banner repeated by the R.section call under it.',
  'concise.py --perturb custom_components/heatpump_optimizer/optimizer.py drops its judged units in memory, as deleting them would', 'c3_fail 10 -> 2; the other two files keep theirs',
  'units whose every stated fact is readable from the identifiers and literals of the statement they sit on, among those the word screen or the first reading named, as judged by reading (C3)',
  'A comment unit states a fact its own statement does not.', 'Delete the units, or state the missing fact; a docstring the linter requires may say why instead.'),
 finding('D5-s1-54','c4','4 comment units in 3 files hold only history (C4)',
  '4 of 4313 comment units recount what a test, a table or an import used to be, and deleting them loses no reason or constraint.',
  'A retired mutant row, the queue order before 2026-11-01, where imports were moved from, and the one row an empty table once held.',
  'concise.py --perturb tools/plan/replan.py drops its judged units in memory, as deleting them would', 'c4_fail 4 -> 2; the other two files keep theirs',
  'units with more than half of their sentences history and no reason or constraint lost on deletion, among those the marker screen or the first reading named, as judged by reading (C4)',
  'A comment unit gives a reason, constraint or unit, not only history.', 'Delete the units.')]
R['findings'] += new
NF = [dict(claim='No other unit of the cells is judged to fail C3 or C4: 107 further C3 and 369 further C4 candidates were read and pass, among them 58 of the 67 the first reading flagged for C3 and 5 of its 7 for C4.'.replace('107', str(sum(v.get('c3') == 'pass' for v in J.values()))).replace('369', str(sum(v.get('c4') == 'pass' for v in J.values()))),
  command=CMD, value='c3_screen=21, c4_screen=368, c3_first_reading=67, c4_first_reading=7, unjudged=0')]
R['non_findings'] += NF; R['harnesses'] += [RD+'concise.py', RD+'links_part2.py']
U = R['unfinished']
U[0]['what'] = U[0]['what'].replace('tried once per URL with curl', 'tried in two sessions with curl (links_part2.py: 0 of 20 answered)')
U[2]['what'] = ('C3 and C4 have no fully executed criterion: concise.py screens every unit by word overlap and history markers, and one reader judged what the screen or the first reading named; '
  'a failing unit that both missed stays unseen. Long units were judged on their opening 260 (C3) or 330 (C4) characters unless they looked borderline. Issue numbers were not resolved: the seat reads no GitHub.')
for c in R['coverage']:
    if c['step'] == 'D5.M2': c['evidence'] = c['evidence'].replace('Each external URL was requested once;', 'Each external URL was requested, the unanswered ones again in part 2 (links_part2.py);')
    if c['step'] == 'D5.M4': c['evidence'] += ' Part 2: concise.py screened all 4313 units for C3 and C4 (10 and 4 fail).'
(H/'REPORT.json').write_text(json.dumps(R, indent=1, ensure_ascii=False))
block = ''
for f in new:
    block += f"### {f['id']} (low, D5.M4) {f['title']}\n\n{f['claim']} {f['mechanism']}\n\n- Value: {f['evidence']['value']} units from `{CMD}`\n- Perturbation: {f['perturbation']['change']}. Observed: {f['perturbation']['observed_value']}\n- Property: {f['phenomenon_property']}\n\n"
def sub(a, b):
    global M
    assert M.count(a) == 1, (M.count(a), a); M = M.replace(a, b)
sub('52 findings, 9 non-findings', f"{len(R['findings'])} findings, {len(R['non_findings'])} non-findings")
sub('\n## Coverage\n', "6. Part 2 (a second session) retried the 20 unanswered links with `links_part2.py`, and ran `concise.py` over all 4313 units for C3 and C4; the seat itself judged every candidate (`concise_judged.json`).\n\n## Coverage\n")
sub('\n## Non-findings\n', '\n' + block + '## Non-findings\n')
sub('\n## Leads\n', f"- {NF[0]['claim']} `{CMD}` -> {NF[0]['value']}\n\n## Leads\n")
a, b = M.index('\n## Unfinished\n'), M.index('\n## Harnesses\n')
M = M[:a] + '\n## Unfinished\n\n' + '\n'.join(f"- {u['step']}: {u['what']}" for u in U) + '\n' + M[b:]
sub('reader_paths.py`\n\n## Exposure', f'reader_paths.py`\n- `{RD}concise.py`\n- `{RD}links_part2.py`\n\n## Exposure')
(H/'REPORT.md').write_text(M)
