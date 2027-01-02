INCOMPLETE

Review of 8efefaa3be32f3729c4862ba60804e2f641d3f4d is running. One blocking finding stands so far:
the heat curve learner no longer gives up its lowering when a room is under the comfort floor and defrosts come every 30 to 40 minutes
(learning_freeze.py:99, Sample.COMFORT among the instant kinds). Default 30 minute interval, a defrost every 35 minutes: 14 h in the median
here, 0.8 h in v12.0.0; every 30 minutes: never in two days here, 0.5 h there. Script: curve_floor.py.
