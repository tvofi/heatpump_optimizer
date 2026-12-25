VERDICT: PASS
head=21796090fdc89e2c534d6db96ad30c6e36fddef5
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
job=ciproxy-tb14-entities
Decision: whether the tools batch can open its pull request after D1.

Planned commands (1 expected script, tests/entities.py, present in the tree):
  tests/entities.py  rc=0  seconds=not recorded

Setup: detached checkout of head; PYTHONPATH=tests/hastub; python 3.14.7; numpy present.
Last line of the log: ALL 3398 ENTITY CHECKS PASSED

FAIL lines: 58 lines start with FAIL, all inside the script's own self-test sections.
They are the planted red cases the self-test prints on purpose (labels such as a3:roster, a4:no_stale,
hb:positive_control), each followed by an ok line naming it a null control or a fails-on-planted check.
Left out of this record as planted, per the brief. Not each one was read individually; the verdict rests on rc=0 and the final ALL PASSED line.

VERDICT: PASS
