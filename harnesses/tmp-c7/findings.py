import json, sys
SP = sys.argv[1]
H = SP + '/out/harness'
P = SP + '/tmp-c7/pert7'
led = [l.rstrip('\n').split('\t') for l in open(SP + '/out/c7_ledger.tsv')]
U = json.load(open(SP + '/tmp-c7/units.json'))
def fails(f):
    return [(U[u][1], u, v) for u, v, _ in led if u.startswith(f + '#') and v.startswith('fail')]
def c5list(f):
    return sorted(l for l, u, v in fails(f) if v == 'fail:C5')
spec = {
 'tests/open_meteo.py': dict(crit='C1', cls='bug', before=1, after=0,
   claim="C1 fails on open_meteo.py#2099801d9d (L77): _load_module's docstring says it loads open_meteo.py 'with its relative imports of .const and .drift intact', but open_meteo.py also imports .replay_doc (MAX_COORDINATE_DECIMALS) and the loader loads replay_doc; a reader trimming the loader to the two named modules breaks the import. C5 fails on #64faadef21 (L655, a 70-word sentence).",
   fixline="with its relative imports of .const, .drift and .replay_doc intact.",
   null="drift.py's relative imports beyond the two the docstring names: 0 (python3 -c over custom_components/heatpump_optimizer/drift.py)",
   fix="Name .replay_doc beside .const and .drift in _load_module's docstring; split the L655 sentence.",
   metric="relative modules open_meteo.py imports (from .X import) that _load_module's docstring's first line does not name"),
 'tests/optimality.py': dict(crit='C1', cls='bug', before=1, after=0,
   claim="C1 fails on optimality.py#3eb4318473 (L1078): 'the thermostat's 0.35x seed and the guess's 0.20x seed are two-zone starts only (mirroring _space_only_starts)'. Executed: _space_only_starts on a single-zone model carries the thermostat 0.35x bang-bang seed (its fractions always include _LOW_ENERGY_START_FRACTION; only the deep 0.20x anchor is two-zone gated), while _dhw_space_starts gates the thermostat 0.35x to two zones. The DHW path mirrors the space-only path for the 0.20x seed only. C5 fails on 13 units (sentences of 42-114 words): lines " + ', '.join(map(str, c5list('tests/optimality.py'))) + ".",
   fixline="comment perturbation: drop '(mirroring _space_only_starts)' -> 0; code perturbation (copy of the package, _dhw_space_starts given the thermostat 0.35x on one zone): PYTHONPATH=tests/hastub CC=<copy> python3 " + H + "/h_opt_mirror.py reads 1 -> 0",
   null="the same comparison on the guess 0.20x seed (which does mirror): NULL=1 PYTHONPATH=tests/hastub python3 " + H + "/h_opt_mirror.py prints 'null(guess-0.20x mirror mismatch): 0'",
   fix="Say the 0.20x guess seed mirrors _space_only_starts' two-zone deep anchor, and that the thermostat 0.35x gating is DHW-path only (single-zone space-only keeps it).",
   metric="1 when the comment claims the mirror and _space_only_starts/_dhw_space_starts disagree on single-zone presence of the thermostat 0.35x seed, else 0"),
 'tests/plants.py': dict(crit='C1', cls='bug', before=3, after=0,
   claim="C1 fails on plants.py#36a9315abb (L196): _pa_result's docstring lists the duty letters ('s','d','b','-') but the code also encodes 'x' (space 0.15 kW + hot water 2 kW), which tests/features.py uses (_PaCoord(duties=\"xx\"), features.py:66431). C1 fails on #e1db85a908 (L987): 'the humid frosting band the winter_cold profile spans (-17 to -3 degC ...)' -- profiles.weather('winter_cold') spans -16.0..-8.0 degC (executed); -17..-3 are the observation points the code feeds the derate. C5 fails on 3 units (lines " + ', '.join(map(str, c5list('tests/plants.py'))) + ").",
   fixline="docstring letters ('s','d','b','x','-') and span '(-16 to -8 degC'",
   null="the same docstring's '90 % humidity' against the humidity its observe() calls pass: 0 mismatches (python3 -c over plants.py's AST)",
   fix="Add 'x' (space 0.15 kW + DHW 2 kW) to _pa_result's docstring; state the winter_cold span as -16 to -8 degC, or say the derate is observed at -17..-3 degC.",
   metric="duty letters _pa_result branches on that its docstring omits + endpoints of the stated winter_cold span that differ from profiles.weather's executed min/max"),
 'tests/profiles.py': dict(crit='C1', cls='bug', before=4, after=0,
   claim="C1 fails on profiles.py#fd6bb08e8b (L51): 'Every other curve here has a cheap:dear ratio of 0.12-0.25' -- executed prices(): summer_negative -0.22, winter_moderate 0.51, flat 1.00 lie outside (winter_extreme 0.12, winter_typical 0.22, summer_typical 0.25, shoulder 0.21 inside). C1 fails on #96844fbf68 (L17): 'sharp 07-09 and 17-20 peaks' -- the evening peak is priced from h>=16 (16:00-19:45). C1 (minor, not in the harness count) on #7b5766b9da (L65): 'ratio 0.52' -- 0.95/1.85 = 0.514.",
   fixline="'ratio of -0.22 to 1.00' (or restrict the sentence to the typical winter/summer curves) and 'sharp 07-09 and 16-19 peaks'",
   null="winter_narrow's stated 'Ratio here is 0.70' against its executed ratio: 0 mismatches",
   fix="Restate the range as holding for winter_typical/winter_extreme/summer_typical/shoulder only, correct the evening peak to 16-20 and winter_moderate's ratio to 0.51.",
   metric="profiles outside the ratio range the winter_narrow comment states (rounded to 2 dp) + 1 if winter_typical's stated peak hours differ from the hours priced >= 2 SEK/kWh"),
 'tests/replay.py': dict(crit='C2', cls='hygiene', before=1, after=0,
   claim="C2 fails on replay.py#02e3048885 (L2095): '``export.py``'s TIBBER_* cite the source' -- tools/replay/export.py binds no TIBBER_* name (0 bindings); TIBBER_PLATFORM and TIBBER_PRICE_KEY, and the core-commit citation, are in custom_components/heatpump_optimizer/replay_doc.py:215-225 (export.py only re-exports tibber_price_candidates from it). The same comment omits the source's third shape <device id>_<key>. C4 fails on #7d9a07641b (L432, the COST_BUDGETS comment, ~140 lines): the large majority recounts past re-records (job and run ids, dates, superseded budgets) while the rule it applies is stated in a few sentences and in derive_cost_classes; deleting the history loses no constraint. C5 fails on 20 units (lines, #7d9a07641b included: " + ', '.join(map(str, sorted(l for l, u, v in fails('tests/replay.py') if 'C5' in v and u != 'tests/replay.py#02e3048885'))) + ").",
   fixline="(``replay_doc.py``'s TIBBER_* cite the source)",
   null="TIBBER_* bindings in replay_doc.py: 2 (the defect is absent for the file that does hold them); export.py: 0",
   fix="Cite replay_doc.py's TIBBER_* (and add the <device id>_<key> shape); cut COST_BUDGETS' re-record history to the rule plus the current derivation, leaving the record to the commit messages.",
   metric="1 if no tracked tools/ or custom_components/ file of the basename the comment cites binds a TIBBER_* name, else 0"),
 'tests/run.sh': dict(crit='C2', cls='hygiene', before=5, after=0,
   claim="C2 fails on run.sh#28ceffbcd6 (L573): tools/audit/w5-partition/coverage_tree.sh is not tracked (the script is tools/coverage/coverage_tree.sh, which run.sh:739 names correctly), and C1 on the same unit: 'the closure.py argument four entries up' -- closure.py) is 14 case arms above coverage_ratchet.py|mutation_table.py). C2 fails on #b12f5af081 (L826): docs/backlog.md and docs/audit-2026-09.md are not tracked at the baseline. C1 fails on #7b0fdb9b4f (L2): 'interleaved output from four concurrent scripts' (and 'sharing the box with three other Python processes') -- executed, the lane-count lines cap JOBS at 3 with nproc answering 16, so at most three scripts run at once. C5 fails on 14 units (lines, the three C1/C2 units included: " + ', '.join(map(str, sorted(l for l, u, v in fails('tests/run.sh') if 'C5' in v))) + ").",
   fixline="tools/coverage/coverage_tree.sh; 'from three concurrent scripts'; '14 entries up'; '(the docs/*.md files)'",
   null="git ls-files tools/coverage/coverage_tree.sh | wc -l -> 1 (run.sh:739's path resolves); gate_lock.py HEAVY_SLOTS=4 against run.sh:378 'pool of four': agrees",
   fix="Correct the coverage_tree.sh path, name the docs claims.py actually opens, say 'three' lanes and drop the positional 'four entries up' for 'the closure.py entry above'.",
   metric="unresolvable repo paths in run.sh's comments (c2paths.py) + 1 if the stated concurrent-script count differs from the executed lane cap + 1 if the stated case-arm distance differs from the parsed one"),
 'tests/structure.py': dict(crit='C1', cls='hygiene', before=4, after=0,
   claim="C1 fails on structure.py#acd896bc90 (L2): 'Every metric is a COUNT (plus one fraction)' -- all 21 values in tests/structure_budgets.json are ints; the fraction (cross_seam_fraction) retired, as structure.py:441 itself says. C2 on the same unit: the metric list names 'coordinator_multiassigned', a key that does not exist (the budget key is coordinator_multiassigned_attrs). C1 fails on #f9ea03b6ac (L496): 'grid_fee.max_abs_component is imported at ``coordinator.py:353``' -- coordinator.py:353 does not hold it; the aliased import is at coordinator.py:319. C2 fails on #1920042351 (L231): tools/audit/README.md is not tracked (the harness contract is dev/audit/README.md). C5 fails on 35 units (#acd896bc90 and the C5-only lines " + ', '.join(map(str, sorted(l for l, u, v in fails('tests/structure.py') if v == 'fail:C5'))) + ").",
   fixline="drop '(plus one fraction)'; 'coordinator_multiassigned_attrs'; '``coordinator.py:319``' (or drop the line number); '(dev/audit/README.md)'",
   null="c2paths.py over tests/typing_ruler.py's comments: 0 unresolvable paths",
   fix="Drop '(plus one fraction)', spell the budget key in full, cite the import by symbol rather than line, and point the thread pin at dev/audit/README.md.",
   metric="unresolvable paths (c2paths.py) + 'plus one fraction' while every budget value is an int + coordinator_* metric names in the docstring that are not budget keys + coordinator.py:N citations whose line lacks max_abs_component"),
 'tests/stress.py': dict(crit='C1', cls='hygiene', before=8, after=0,
   claim="C1 fails on stress.py#f573e9c7ad (L243, SOLVE_RATIO_WOBBLE): it states 'against this 782.11 ceiling', 'keeps the live ceiling (860x) under DETECTION_TARGET times the dearest recorded ratio (2 x 546.76 = 1094)' and 'The 782.11 constant stays the M1 derivation' -- SOLVE_BUDGET_RATIO's default is 352.15, the live ceiling 352.15 x 1.10 = 387.4, the dearest recorded ratio in tests/stress_budgets.json 254.29. C1 on #cbab2481f3 (L261, live_solve_budget_ratio): 'SOLVE_BUDGET_RATIO is the M1-derived detection floor' -- per L185's own record it was re-derived on a Linux container (F2.5) and rescaled on a 4-core Linux box. C1 on #9bdcf751f9 (L317): 'the dearest scenario in the sweep (553.04x its reference on this box today' -- recorded worst 254.29. C1 on #1419655a7b (L3786): 'this tree's ceiling ... 244.07 x 1.0455 = 255.2, which 268.5 (the live ceiling) covers' -- live is 387.4. C1 on #dd869213bc (L450) and #a8855dd1b0 (L1274): 'the two simulate seams' -- SolverWork meters three ThermalModel seams (simulate_step, simulate_trajectory_batch, simulate_dhw_step), the third on the same kernel-cost clock (stress.py:976). C5 fails on 92 units in all (89 of them C5 alone; sentences over 40 words; ledger rows).",
   fixline="the current numbers (352.15, 387x, 2 x 254.29, 254.29x, 387.4), 'Linux-derived', 'the three simulate seams'",
   null="SCENARIO_BUDGET_FACTOR's comment 'STAYS AT 3.0' against its default 3.0: 0 mismatches",
   fix="Rewrite the wobble and live-ceiling comments against SOLVE_BUDGET_RATIO 352.15 (or state the inequality without frozen numbers), drop 'M1-derived', '553.04x ... today' and 'two simulate seams'.",
   metric="numbers/claims the comments present as current (ceiling, live ceiling, dearest recorded, M1 origin, 'today' ratio, seam count) that differ from the constants, budget table and SolverWork class body"),
 'tests/typing_ruler.py': dict(crit='C1', cls='hygiene', before=1, after=0,
   claim="C1 fails on typing_ruler.py#68f4df9085 (L2, module docstring): 'FOUR GUARDS, because a count is only worth what its guards are worth' enumerates guards 1-4, but the script runs a fifth (guard 5: the pinned-census re-exec, typing_ruler.py:695-930), and executing `python3 tests/typing_ruler.py` prints checks named 'guard 5: ...'. C5 fails on 7 units (lines, the docstring included: " + ', '.join(map(str, sorted(l for l, u, v in fails('tests/typing_ruler.py') if 'C5' in v))) + ").",
   fixline="'FIVE GUARDS,' (and a fifth item)",
   null="the perturbed copy reads 0; the run prints guard numbers {2, 5}, none above five",
   fix="Add guard 5 (the local pinned census via HPO_TYPING_PYTHON) to the docstring's guard list and count.",
   metric="1 if the highest guard number the executed source lane prints exceeds the docstring's stated guard count, else 0"),
 'tests/solar_alignment.py': dict(crit='C5', cls='hygiene', before=3, after=0,
   claim="C5 fails on solar_alignment.py#262f6d9a13 (L63) and #7d85797219 (L67): '(item 7)', '(item 9)', '(#1)' and 'T1' refer to a numbered list neither the file, the code, nor any document the units name defines.",
   fixline="the three references removed",
   null="the same pattern over tests/profiles.py: 0",
   fix="Replace the item numbers with the feature names (learned price prior, PV surplus model, grid-fee parse cache).",
   metric="'(item N)' and '(#1) ' references in the file's comments"),
 'tests/plan_view.py': dict(crit='C5', cls='hygiene', before=1, after=0,
   claim="C5 fails on plan_view.py#07711a6f1d (L72): '(items 16, 7)' names entries of a list the file and its cited documents do not define. C5 also on #b0f47cbf23 (L141, a 55-word sentence).",
   fixline="'(items 16, 7)' removed",
   null="the same pattern over tests/profiles.py: 0",
   fix="Drop the item numbers or name what they refer to; split the L141 sentence.",
   metric="'(items N, M)' references in the file's comments"),
}
c5only = ['tests/rolling.py', 'tests/throwaway_git.py', 'tests/validate.py', 'tests/wood_advisor.py', 'tests/worker_deadlines.py']
c5ab = {'tests/rolling.py': (4, 3), 'tests/throwaway_git.py': (1, 0), 'tests/validate.py': (2, 1), 'tests/wood_advisor.py': (1, 0), 'tests/worker_deadlines.py': (2, 1)}
out = []; n = 0
for f, s in spec.items():
    n += 1
    fl = fails(f)
    base = f.split('/')[-1]
    copy = P + '/' + base
    out.append(dict(id=f'D5-k3-c7-{n}', dimension='D5', claim=s['claim'],
        evidence=[f'{f}:{l}' for l, u, v in sorted(fl)],
        harness=f'PYTHONPATH=tests/hastub python3 {H}/h7.py {f}',
        metric=s['metric'],
        perturbation=f"in a temp copy ({copy}) the comment fixed to {s['fixline']}; PYTHONPATH=tests/hastub python3 {H}/h7.py {f} --src {copy}: before: {s['before']}, after: {s['after']}",
        null_control=s['null'], severity='low', owning_seam=f, fix=s['fix'], criterion=s['crit'], **{'class': s['cls']}))
for f in c5only:
    n += 1
    fl = fails(f); base = f.split('/')[-1]
    a, b = c5ab[f]
    units = ', '.join(f"{u.split('#')[1]} (L{l}, {v.split(chr(9))[0]})" for l, u, v in sorted(fl))
    out.append(dict(id=f'D5-k3-c7-{n}', dimension='D5',
        claim=f"C5 ('no sentence over 40 words') fails on {len(fl)} unit(s) of {f}: " + '; '.join(f"#{u.split('#')[1]} L{l}: {[r for r in led if r[0]==u][0][2]}" for l, u, v in sorted(fl)) + ". C1-C4 held on every other unit of the file.",
        evidence=[f'{f}:{l}' for l, u, v in sorted(fl)],
        harness=f'python3 {H}/c5count.py {f} --only {SP}/chunks/c7_units.tsv',
        metric='D5 comment units of the file (this slice) holding a sentence over 40 words, by c5count.py\'s splitter',
        perturbation=f"in a temp copy ({P}/c5_{base}) one over-long unit removed (a comment's lines deleted, or a docstring shortened to one sentence); python3 {H}/c5count.py {f} --only {SP}/chunks/c7_units.tsv --src {P}/c5_{base}: before: {a}, after: {b}",
        null_control=f'python3 {H}/c5count.py tests/profiles.py -> 0',
        severity='low', owning_seam=f, fix='Split each listed sentence at its clause boundaries.', criterion='C5', **{'class': 'hygiene'}))
with open(SP + '/out/c7_findings.jsonl', 'w') as fh:
    for o in out: fh.write(json.dumps(o) + '\n')
print(len(out))
covered = {e.split(':')[0] for o in out for e in o['evidence']}
print(sorted({u.split('#')[0] for u, v, _ in led if v.startswith('fail')} - covered))
