#!/usr/bin/env python3
"""V3: runs every grep seam_rule of the 13 findings and counts the lines. Run from the tree's root: python3 $HOME/verify-D12-2/seams.py"""
import json,os,subprocess
d=json.load(open(os.environ['HOME']+'/FINDINGS.json'));d=d if isinstance(d,list) else d['findings']
for f in d:
    c=f['seam_rule'].split('  (')[0]
    if c.startswith('grep'):
        r=subprocess.run(c,shell=True,capture_output=True,text=True).stdout.strip().split('\n'); print(f"RESULT seams_{f['id']}={len(r)} lines"); print('\n'.join('   '+x.replace('custom_components/heatpump_optimizer/','')[:165] for x in r[:18]))
