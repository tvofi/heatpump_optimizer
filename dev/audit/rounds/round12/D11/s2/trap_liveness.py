#!/usr/bin/env python3
# Purpose: whether the traps in dev/programme/HANDOVER.md that state a defect in
#   a named instrument (or an owed/unrouted fix) still describe the tree. One
#   probe per such trap reads the instrument the trap names and answers whether
#   the trap's premise still holds; the trap is located by an anchor string so a
#   moved line does not break the probe.
# Metric: RESULT stale_traps = probed traps whose premise the tree contradicts
#   (the instrument was fixed, the owed group is `done`, the "unrouted" item has
#   a root-cause record) while the trap text still states the premise.
# Command: python3 dev/audit/rounds/round12/D11/s2/trap_liveness.py
# Count key: the probes below, each reading the named production/instrument file.
# Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox.
# Expected at baseline: probed=7, stale_traps=6 (the policy_lint --budgets trap is
#   the live control).
# Perturbation: restore closeout.py's old default (`--orch-root`, default
#   "~/hpo-orch") -> stale_traps 6 -> 5.
import glob
import json
import re
import sys

H = open('dev/programme/HANDOVER.md', encoding='utf-8').read()


def src(p):
    return open(p, encoding='utf-8', errors='replace').read()


def stage(roster, group):
    r = json.load(open(roster))
    for g in r['groups']:
        if g.get('group') == group:
            return (g.get('resume') or {}).get('stage')
    return None


# (anchor in HANDOVER.md, premise text, probe returning True when the premise still holds)
PROBES = [
    ('`closeout.py --apply` with its default `--orch-root` deletes',
     'closeout.py has a non-empty --orch-root default',
     lambda: not re.search(r'add_argument\("--orch-root", default=""', src('tools/audit/seat/closeout.py'))),
    ('The plan page\'s closure date is not the closure date',
     'R11-PRE-PLAN-RENDER has not built the render (stage != done)',
     lambda: stage('dev/programme/rosters/wave-r11-groups.json', 'R11-PRE-PLAN-RENDER') != 'done'),
    ('Four instrument or lane flakes read as reds',
     '"Unrouted": no root-cause record covers PC-1113-21',
     lambda: not any('PC-1113-21' in src(p) for p in glob.glob('dev/audit/rca/*.md'))),
    ('`merge_pr.sh` stops on `UNSTABLE` when only an optional context is red',
     'merge_pr.sh stops on UNSTABLE with only non-required reds',
     lambda: 'UNSTABLE with every red non-required' not in src('tools/audit/seat/merge_pr.sh')),
    ('`body_push.sh`\'s predictor does not run the layout guard',
     'ci_predict.py (body_push.sh\'s predictor) runs no layout guard',
     lambda: not re.search(r'def layout_preds\(', src('tools/pr/ci_predict.py'))),
    ('(`R10-FLY-MUTANT-RESTORE` owes the shared helper)',
     'R10-FLY-MUTANT-RESTORE is not done',
     lambda: stage('dev/programme/rosters/wave-r10-groups.json', 'R10-FLY-MUTANT-RESTORE') != 'done'),
    ('`policy_lint.mjs --budgets` exits 0 whatever it prints',
     '--budgets exits 0 unconditionally',
     lambda: bool(re.search(r"if \(has\('--budgets'\)\) return cmdBudgets\(files\), process\.exit\(0\)", src('tools/policy/policy_lint.mjs')))),
]


def main():
    stale = 0
    probed = 0
    flat = re.sub(r'\s+', ' ', H)
    for anchor, premise, probe in PROBES:
        a = re.sub(r'\s+', ' ', anchor)
        if a not in flat:
            print(f'GONE trap no longer in HANDOVER.md: {anchor[:60]}')
            continue
        probed += 1
        line = H[:H.find(anchor.split(' ')[0])].count('\n') + 1 if anchor.split(' ')[0] in H else '?'
        holds = probe()
        if not holds:
            stale += 1
        print(f"{'LIVE ' if holds else 'STALE'} {premise} :: trap '{anchor[:60]}'")
    print(f'RESULT probed={probed} count')
    print(f'RESULT stale_traps={stale} count')
    return 0


if __name__ == '__main__':
    sys.exit(main())
