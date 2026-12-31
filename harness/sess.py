import sys,os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'tests'); import mutation_table as m
D=Path(os.environ['HOME'])/'rv/p'; st=sys.argv[1]=='stop'
with ThreadPoolExecutor(2) as ex: list(ex.map(lambda s:m.run_script(s,D,300,stop=st),['slow.py']))
