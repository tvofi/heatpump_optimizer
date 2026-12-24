import sys,os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
hass, entry, coord = make()
sws = switches(hass, entry, coord)
print(sorted(sws))
d = run(cycle(coord))
print(sorted(d.keys())[:400])
