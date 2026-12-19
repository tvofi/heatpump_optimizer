# 1 when dhw_schedule.format_day_selector's docstring names a value for "all seven" days that the
# function does not return; 0 when they agree. Arg: optional module copy, or '-' for the tree;
# NULL=1 checks the sibling claim "weekdays" for Monday-Friday instead (true at baseline).
import os, re, sys; sys.path.insert(0, sys.path[0])
from load import load
m = load('dhw_schedule', sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != '-' else None)
if os.environ.get('NULL'):
    print(int(m.format_day_selector([0, 1, 2, 3, 4]) != 'weekdays'))
else:
    claimed = re.search(r'or "(.*?)" for all seven', m.format_day_selector.__doc__).group(1)
    print(int(m.format_day_selector(list(range(7))) != claimed))
