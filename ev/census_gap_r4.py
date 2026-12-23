"""Reviewer-built, round 4: is json.dumps in the PR's own enumeration? argv: <head tree>"""
import sys
sys.path[:0]=[sys.argv[1]+'/tests',sys.argv[1]+'/tests/hastub']
import arch_score as A
c=A.stdlib_callers(); print('stdlib_callers', len(c)); print('json functions listed:', sorted(k for k in c if k[0].startswith('json')))
for k in (('json/__init__.py','dumps'),('json/__init__.py','dump'),('urllib/parse.py','urlencode'),('shutil.py','copytree'),('shutil.py','move')): print(k, k in c)
