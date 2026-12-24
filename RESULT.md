VERDICT: PASS
head=081d8b5b646fc96c039445dfc099a344581bb877
checkout=e99f8edad0a8fa456d93d75e94181a2c191a00bd (detached)
base=37b1d71b55b40c929bc026e57fbfbebca4f203ed
environment: python 3.14.7, numpy 2.5.5, PYTHONPATH=tests/hastub
planned commands:
- python3 tools/audit/archscore/score.py --diff 37b1d71b55b40c929bc026e57fbfbebca4f203ed 081d8b5b646fc96c039445dfc099a344581bb877 -> rc=0
FAIL lines: none

Console text (run.log):
    | Architecture score: dS +0.0018 IMPROVES
    |   coord_footprint 2470 -> 2467  +0.0018

DONE
