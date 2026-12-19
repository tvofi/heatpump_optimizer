"""Harness: does 'one rule per line, month/weekday/time parts each optional' hold through grid_fee.parse_rules?

    PYTHONPATH=tests/hastub python3 ../tmp_c_de_01/grid_fee_lines.py [--root DIR]

Instrumented symbol: custom_components.heatpump_optimizer.grid_fee:parse_rules (and spec_problem, the
options page's verdict). Arms: two-line specs, each line a valid rule on its own (the documented example
plus a second line). Count key: a spec whose parse_rules result does not have exactly 2 rules, or that
spec_problem refuses, counts as one refused spec. The claim units are de.json
options/step/grid_fees/data_description/grid_fee_rules sentence 0 and options/error/invalid_grid_fee_rules
sentence 1 ("Eine Regel pro Zeile").
Null control: second lines that start with a letter (month or weekday) -- must count 0.
Prints RESULT refused=<n> of <m> digit-first arms; RESULT null_refused=<n> of <m>.
"""
import sys, os, importlib
root = sys.argv[sys.argv.index('--root') + 1] if '--root' in sys.argv else '.'
sys.path.insert(0, os.path.abspath(root)); sys.path.insert(0, os.path.join(os.path.abspath(root), 'tests/hastub'))
g = importlib.import_module('custom_components.heatpump_optimizer.grid_fee')
FIRST = 'Nov-Mar Mon-Fri 06:00-22:00 = 0.25'   # the documented example, ends in a digit
DIGIT_FIRST = ['22:00-06:00 = 0.1', '06:00-22:00 = 0,05', '00:00-24:00 = 0.07', '17:00-20:00 = 0.3']
LETTER_FIRST = ['Apr-Oct 06:00-22:00 = 0.1', 'Sat-Sun = 0.05', 'Jul = 0.07', 'Mon-Fri 17:00-20:00 = 0.3']
def refused(second):
    spec = FIRST + '\n' + second
    try:
        n = len(g.parse_rules(spec))
    except g.GridFeeError:
        return True
    return n != 2 or g.spec_problem(spec) is not None
bad = [s for s in DIGIT_FIRST if refused(s)]
null = [s for s in LETTER_FIRST if refused(s)]
print('refused arms:', bad)
print(f'RESULT refused={len(bad)} of {len(DIGIT_FIRST)}')
print(f'RESULT null_refused={len(null)} of {len(LETTER_FIRST)}')
