"""Does a lost switch show up as an input problem for good? Uses the group's own helpers."""
import os
s = open('tests/features_dhw.py').read()
at = s.index('for _al_mode, _al_entity in (("control"')
src = s[:at] + '''
for mode, ent in (("control", _AL_NEW), ("observe", _AL_NEW), ("observe", None)):
    c = _al_lost_run(mode=mode, entity=ent)
    for i in range(3):
        _al_cycle(c, 200 + i)
    h = c._input_health
    print("PROBE", mode, ent, "lost", c._legionella.disinfect.lost, "health", h.problem_entity_ids, h.problem_messages())
'''
import sys
sys.path.insert(0, 'tests')
exec(compile(src, 'tests/features_dhw.py', 'exec'), {'__name__': '__main__', '__file__': os.path.abspath('tests/features_dhw.py')})
