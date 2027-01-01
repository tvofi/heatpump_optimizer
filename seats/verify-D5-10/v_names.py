"""v_names.py: for the metric names three archscore docstrings give (D5-s10-14, -36, -44, -45, -46): tracked files holding the name outside dev/audit, and archscore .py CODE lines computing it. Run from a clone of the baseline."""
import subprocess,re
for n in("dead_by_reachability","private_reach","coord_footprint_v1","a1_coord_writers_multi","a1_params_over_10","coord_footprint"):
    f=subprocess.run(["git","grep","-lw",n,"--",":!dev/audit"],capture_output=True,text=True).stdout.split()
    c=subprocess.run(["git","grep","-nw",n,"--","tools/audit/archscore/*.py","tests/*.py"],capture_output=True,text=True).stdout.splitlines()
    print(n,"files",f,"| code/comment lines",[x[:170] for x in c][:6])
