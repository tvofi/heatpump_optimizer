"""The line's rules as tests, and a mutant of the prototype for each: every mutant must be refused.

usage: PYTHONPATH=.:tests/hastub python3 test_line.py
"""
import json, pathlib, sys, types
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[6]
SRC = (HERE / 'all_well.py').read_text('utf-8')
ISSUES = json.loads((ROOT / 'custom_components/heatpump_optimizer/strings.json').read_text('utf-8'))['issues']
TEXTS = json.loads((HERE / 'texts.json').read_text('utf-8'))
from custom_components.heatpump_optimizer import messages

CALM = {'well', 'learning', 'away', 'room_not_measured', 'off', 'starting'}


def rules(aw):
    """Yield (rule, holds)."""
    F = aw.Facts
    say = lambda **kw: aw.line(F(**kw)).state
    up = lambda *ids, ignored=False: {k: ignored for k in ids}
    yield 'nothing wrong reads well', say() == 'well'
    yield 'each urgent notice is told as urgent, ignored or not', all(say(notices=up(k, ignored=i)) in ('too_cold', 'act_now')
        for k in ISSUES if messages.row_of(k).urgency == 'act_now' for i in (False, True))
    yield 'a notice the table does not name asks for a look', say(notices=up('dhw_legionella_overdue_never')) == 'look' and say(notices=up('from_another_version')) == 'look'
    yield 'a question about the settings changes nothing', all(say(notices=up(k)) == 'well' for k in ISSUES if messages.row_of(k).group == 'settings')
    yield 'an input without a reading is never well', all(say(silent=('x',), away=a, learned=l, measured=m) == 'cannot_see' for a in (0, 1) for l in (0, 1) for m in (True, None))
    yield 'listed rooms that are all silent are never well', say(measured=False) == 'cannot_see' and aw.line(F(measured=False)).because == ('room',)
    yield 'old prices are never well', say(notices=up('price_feed_stale_network')) == 'cannot_see'
    yield 'a failed or hung update is never well, and is said before "making the plan"', say(heard=False) == 'cannot_see' == say(heard=False, planned=False, tried=False)
    yield 'no room sensor is no fault', say(measured=None) == 'room_not_measured' == say(measured=None, notices=up('cold_unwatched')) and 'room_not_measured' not in aw.ASKS
    yield 'a cold house stands over everything', say(off=True, solving=False, heard=False, notices=up('house_cold', 'pump_fault_hold')) == 'too_cold'
    yield 'an urgent notice stands over Off', say(off=True, solving=False, notices=up('pump_fault_hold')) == 'act_now'
    yield 'Off is calm, whatever is silent', say(off=True, solving=False, planned=False, silent=('x',)) == 'off'
    yield 'comfort and boost make no plan and miss none', say(solving=False, planned=False) == 'well'
    yield 'before the first plan', say(planned=False, tried=False) == 'starting'
    yield 'a plan that is gone', say(planned=False) == 'no_plan'
    yield 'ignoring "no plan" does not bring "making the plan" back', say(planned=False, tried=False, notices=up('no_plan_after_start', ignored=True)) == 'no_plan'
    yield 'ignoring a look silences it', say(notices=up('freq_watchdog', ignored=True)) == 'well' and say(notices=up('freq_watchdog')) == 'look'
    yield 'what cannot be seen is said before what needs a look', say(silent=('x',), notices=up('freq_watchdog')) == 'cannot_see'
    yield 'away and learning are calm and in this order', say(away=True, learned=False) == 'away' and say(learned=False) == 'learning'
    yield 'the cause goes with the state', aw.line(F(notices=up('pump_fault_hold', 'freq_watchdog'))).because == ('pump_fault_hold',) and aw.line(F(silent=('a', 'b'))).because == ('a', 'b')
    yield 'six languages have every state and no other', len(TEXTS) == 6 and all(set(t['state']) == set(aw.STATES) for t in TEXTS.values())
    yield 'calm and asking are the two halves', CALM | aw.ASKS == set(aw.STATES) and not CALM & aw.ASKS


def load(src):
    mod = types.ModuleType('aw'); exec(compile(src, 'all_well.py', 'exec'), mod.__dict__); return mod


bad = [r for r, ok in rules(load(SRC)) if not ok]
print(sum(1 for _ in rules(load(SRC))), 'rules, refused by the prototype:', bad or 'none')
MUTANTS = (
    ('"too_cold" in by', 'False'), ('"act_now" in by', 'False'), ('not f.heard', 'False'), ('not f.tried and "no_plan" not in by', 'not f.tried'),
    ('f.measured is False', 'f.measured is None'), ('f.measured is None', 'False'), ('if not ignored or word in ("too_cold", "act_now", "no_plan"):', 'if not ignored:'),
    ('if not ignored or word in ("too_cold", "act_now", "no_plan"):', 'if True:'), ('"act_now", "no_plan"):', '"act_now"):'), ('(*f.silent,', '('), ('return "look" if found', 'return None if found'),
    ('none = f.solving and not f.planned', 'none = not f.planned'), ('not f.learned', 'False'), ('("away", f.away, ())', '("away", False, ())'),
    ('*by.get("cannot_see", ())', ''), ('("off", f.off, ())', '("off", False, ())'), ('"look" in by', 'False'), ('("no_plan", none,', '("no_plan", False,'),
    ('"cold_unwatched": None', '"cold_unwatched": "look"'), ('"price_feed_stale": "cannot_see"', '"price_feed_stale": None'),
    ('(("room",) if f.measured is False else ())', '()'), ('"house_cold": "too_cold"', '"house_cold": "look"'), ('"pump_fault_hold": "act_now"', '"pump_fault_hold": "look"'),
)
alive = []
for a, b in MUTANTS:
    if SRC.count(a) != 1: print('no single place for', a, SRC.count(a)); continue
    if all(ok for _, ok in rules(load(SRC.replace(a, b)))): alive.append((a, b))
print(len(MUTANTS), 'mutants of the prototype, still alive:', alive or 'none')
sys.exit(bool(bad or alive))
