VERDICT: FAIL (see failing or absent command lines)
head=66f87cfed2132e7a22e5eb67ac97433572ef3cfe
target=origin/main 88b4b39842505cf7c2b084d1c38ee3a5de9623ee
PLANNED COMMANDS:
  tests/features_dhw.py 0 seconds=9
  tests/features_surface.py 0 seconds=88
  tests/features_actuation.py 0 seconds=83
  tests/features_cycle.py 0 seconds=2
  tests/features_inputs.py 0 seconds=38
  tests/features_model.py 0 seconds=129
  tests/features_estimates.py absent seconds=0
RESULTS:
tests/features_dhw.py rc=0 seconds=9
tests/features_surface.py rc=0 seconds=88
tests/features_actuation.py rc=0 seconds=83
tests/features_cycle.py rc=0 seconds=2
tests/features_inputs.py rc=0 seconds=38
tests/features_model.py rc=0 seconds=129
tests/features_estimates.py rc=absent seconds=0
FAIL LINES:
== tests/features_estimates.py (rc=absent), last 40 lines:
    | ABSENT tests/features_estimates.py: file not present at pinned head
== tests/features_estimates.py FAIL lines with 3 after:
