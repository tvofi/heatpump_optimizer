import sys; sys.path.insert(0,'.')
from custom_components.heatpump_optimizer import config_flow as cf
from collections import defaultdict
d=defaultdict(list)
for n in cf._MENU_NODES: d[n.menu].append(getattr(n,'step',None) or getattr(n,'key',None) or n[0])
for k,v in d.items(): print(k,'->',v)
