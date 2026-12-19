#!/usr/bin/env python3
# Purpose: whether each policy_lint.mjs size cap holds, which sit at zero
#   headroom, and whether the budgets class is alive (an addition past a cap is
#   refused by the lint, not only shown in the table).
# Metric: RESULT over_line_cap / over_token_cap = per-file rows of
#   `policy_lint.mjs --budgets` whose measured value exceeds its cap;
#   zero_headroom_* = rows where measured == cap; budgets_errors = count of
#   `[budgets]`-class error lines the default (CI) run `policy_lint.mjs` prints
#   with --lint (budgets is a corpus check: it runs only on the no-argument run,
#   never on `policy_lint.mjs <file>`, and `--budgets` always exits 0).
# Command: python3 dev/audit/rounds/round12/D11/s2/budget_headroom.py --lint
# Count key: the rows and error lines policy_lint.mjs itself prints.
# Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox.
# Perturbation: append one line to a zero-headroom file (e.g.
#   dev/governance/dimensions/D11.md, 126/126) -> over_line_cap 0 -> 1 and
#   budgets_errors 0 -> >=1 under --lint.
import argparse
import re
import subprocess
import sys

ROW = re.compile(r'^(\S+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)')
AGG = re.compile(r'^(always-loaded|corpus|role \w+):?\s+~(\d+) tokens, cap (\d+) \+band (\d+) = (\d+)')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--lint', action='store_true')
    a = ap.parse_args()
    out = subprocess.run(['node', 'tools/policy/policy_lint.mjs', '--budgets'], capture_output=True, text=True).stdout
    rows, aggs = [], []
    for line in out.splitlines():
        m = ROW.match(line)
        if m:
            rows.append((m[1], int(m[2]), int(m[3]), int(m[4]), int(m[5])))
            continue
        m = AGG.match(line.strip())
        if m:
            aggs.append((m[1], int(m[2]), int(m[3]), int(m[5])))
    over_l = [r[0] for r in rows if r[1] > r[2]]
    over_t = [r[0] for r in rows if r[3] > r[4]]
    zero_l = [r[0] for r in rows if r[1] == r[2]]
    zero_t = [r[0] for r in rows if r[3] == r[4]]
    for r in rows:
        print(f'ROW {r[0]} lines {r[1]}/{r[2]} headroom={r[2]-r[1]} tokens {r[3]}/{r[4]} headroom={r[4]-r[3]}')
    for name, v, cap, capband in aggs:
        print(f'AGG {name} {v} cap={cap} cap+band={capband} over_recorded_cap={v > cap} headroom_to_band={capband - v}')
    print('OVER_LINE', ' '.join(over_l))
    print('ZERO_LINE', ' '.join(zero_l))
    print(f'RESULT capped_files={len(rows)} count')
    print(f'RESULT over_line_cap={len(over_l)} count')
    print(f'RESULT over_token_cap={len(over_t)} count')
    print(f'RESULT zero_headroom_lines={len(zero_l)} count')
    print(f'RESULT zero_headroom_tokens={len(zero_t)} count')
    print(f'RESULT aggregates_over_cap_plus_band={sum(1 for _, v, _c, cb in aggs if v > cb)} count')
    print(f'RESULT aggregates_over_recorded_cap={sum(1 for _, v, c, _cb in aggs if v > c)} count')
    if a.lint:
        lo = subprocess.run(['node', 'tools/policy/policy_lint.mjs'], capture_output=True, text=True)
        errs = [l for l in lo.stdout.splitlines() if re.search(r'\bERROR\b.*\[budgets\]|\[budgets\].*\berror', l, re.I)]
        tot = re.search(r'TOTAL: (\d+) error', lo.stdout)
        print(f'RESULT lint_total_errors={tot[1] if tot else "NA"} count')
        for l in errs:
            print('LINT', l.strip()[:220])
        print(f'RESULT budgets_errors={len(errs)} count')
        print(f'RESULT lint_rc={lo.returncode} code')
    return 0


if __name__ == '__main__':
    sys.exit(main())
