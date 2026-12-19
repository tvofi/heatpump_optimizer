import sys, subprocess, json
SP = sys.argv[1]
ids = [l.split('\t') for l in open(SP + '/chunks/c7_units.tsv')]
manual = {
 'tests/open_meteo.py#2099801d9d': 'fail:C1\tdocstring names .const and .drift as the relative imports kept; open_meteo.py also imports .replay_doc and the loader loads it',
 'tests/optimality.py#3eb4318473': 'fail:C1\t"mirroring _space_only_starts": _space_only_starts carries the thermostat 0.35x seed single-zone too (h_opt_mirror reads 1)',
 'tests/plan_view.py#07711a6f1d': 'fail:C5\t"(items 16, 7)" names a numbered list nowhere defined in the file or a named document',
 'tests/plants.py#36a9315abb': "fail:C1\tdocstring lists duties ('s','d','b','-'); the code also encodes 'x' (space 0.15 kW + DHW 2 kW), used by features.py _PaCoord(duties=\"xx\")",
 'tests/plants.py#e1db85a908': 'fail:C1\t"the winter_cold profile spans (-17 to -3 degC)": profiles.weather(winter_cold) spans -16..-8 degC',
 'tests/profiles.py#fd6bb08e8b': 'fail:C1\t"Every other curve here has a cheap:dear ratio of 0.12-0.25": summer_negative (-0.22), winter_moderate (0.51), flat (1.00) lie outside',
 'tests/profiles.py#96844fbf68': 'fail:C1\t"sharp 07-09 and 17-20 peaks": the evening peak is priced 16:00-19:45 (h>=16)',
 'tests/profiles.py#7b5766b9da': 'fail:C1\t"ratio 0.52": 0.95/1.85 = 0.514',
 'tests/replay.py#02e3048885': "fail:C2\t\"export.py's TIBBER_* cite the source\": tools/replay/export.py defines no TIBBER_* name; TIBBER_PLATFORM/TIBBER_PRICE_KEY and the citation are replay_doc.py's",
 'tests/replay.py#7d9a07641b': 'fail:C4+C5\tCOST_BUDGETS comment: ~140 lines, the large majority re-record history (job ids, dates, past budgets) whose reasons survive in the rule sentences; sentences over 40 words',
 'tests/run.sh#7b0fdb9b4f': 'fail:C1+C5\t"interleaved output from four concurrent scripts" / "three other Python processes": the lane count is capped at 3 (JOBS>3 -> 3)',
 'tests/run.sh#28ceffbcd6': 'fail:C2+C1\ttools/audit/w5-partition/coverage_tree.sh is not tracked (tools/coverage/coverage_tree.sh is); "the closure.py argument four entries up" is 14 case arms up',
 'tests/run.sh#b12f5af081': 'fail:C2+C5\tdocs/backlog.md and docs/audit-2026-09.md are not tracked at the baseline',
 'tests/solar_alignment.py#262f6d9a13': 'fail:C5\t"(item 7)", "(item 9)" name a numbered list the file and the code do not define',
 'tests/solar_alignment.py#7d85797219': 'fail:C5\t"(#1)" and "T1" name a list item the file does not define',
 'tests/structure.py#acd896bc90': 'fail:C1+C2+C5\t"Every metric is a COUNT (plus one fraction)": every budget value is an int (the fraction retired, line 441); "coordinator_multiassigned" is not a budget key (coordinator_multiassigned_attrs)',
 'tests/structure.py#f9ea03b6ac': 'fail:C1\t"imported at coordinator.py:353": the aliased import is at coordinator.py:319',
 'tests/structure.py#1920042351': 'fail:C2\ttools/audit/README.md is not tracked (the harness contract is dev/audit/README.md)',
 'tests/stress.py#f573e9c7ad': 'fail:C1\tstates "this 782.11 ceiling", "the live ceiling (860x)", "2 x 546.76 = 1094" and "The 782.11 constant stays the M1 derivation"; SOLVE_BUDGET_RATIO is 352.15, live 387.4, recorded worst 254.29',
 'tests/stress.py#cbab2481f3': 'fail:C1\t"SOLVE_BUDGET_RATIO is the M1-derived detection floor": the value 352.15 was re-derived on a Linux container then a 4-core Linux box (L185 comment), not M1',
 'tests/stress.py#9bdcf751f9': 'fail:C1\t"553.04x its reference on this box today": the recorded dearest ratio is 254.29',
 'tests/stress.py#1419655a7b': 'fail:C1\t"244.07 x 1.0455 = 255.2, which 268.5 (the live ceiling) covers": the ceiling is 352.15, live 387.4',
 'tests/stress.py#dd869213bc': 'fail:C1+C5\t"the two simulate seams": SolverWork meters three ThermalModel seams (step, batch, DHW step) on the kernel-cost channel',
 'tests/stress.py#a8855dd1b0': 'fail:C1\t"CPU milliseconds spent inside the two simulate seams": three seams are metered (simulate_dhw_step added round-6)',
 'tests/typing_ruler.py#68f4df9085': 'fail:C1+C5\t"FOUR GUARDS": the script runs a fifth (guard 5, the pinned census re-exec), whose checks it prints',
}
c5 = {}
files = sorted({i[0].split('#')[0] for i in ids})
for f in files:
    out = subprocess.check_output([sys.executable, SP + '/tmp-c7/c5count.py', f, '--only', SP + '/chunks/c7_units.tsv', '--list'], text=True)
    for l in out.splitlines()[:-1]:
        u, line, w = l.split('\t'); c5[u] = int(w)
rows = []
for uid, line, kind, text in ids:
    if uid in manual:
        v = manual[uid]
        if uid in c5 and 'C5' not in v.split('\t')[0]:
            a, b = v.split('\t', 1); v = f'{a}+C5\t{b}; a sentence of {c5[uid]} words'
        rows.append(f'{uid}\t{v}')
    elif uid in c5:
        rows.append(f'{uid}\tfail:C5\ta sentence of {c5[uid]} words (c5count.py)')
    else:
        rows.append(f'{uid}\tok\tC1-C5 held (C2 identifiers/paths resolved by auto.py and c2paths.py; claims checked against code where checkable)')
open(SP + '/out/c7_ledger.tsv', 'w').write('\n'.join(rows) + '\n')
print(len(rows), sum(1 for r in rows if '\tfail' in r))
json.dump(c5, open(SP + '/tmp-c7/c5.json', 'w'))
