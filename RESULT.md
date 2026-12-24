# RESULT: ciproxy-job-nzone-learner-p2-step5-features

VERDICT: FAIL

reason: tests/features.py rc 1 -- one FAIL, the #1523 class check (stale disposition ['_apply_split'], 30 feeders, none undispositioned).

head=4804da1f5e767f46774ad7a61462bbf782362320 (per brief)
checked-out=413f7aa220c1922cb8e3a40098a1ce4a821dea23 (detached; 4804da1 is an ancestor of it; run.sh printed 'tree 413f7aa...')
command: PYTHONPATH=tests/hastub bash nzone_learner_probe/run.sh features
rc: run.sh printed 'tests/features.py rc 1' (1 of 6488 feature checks failed, 1398 s); the wrapper exit of run.sh was 0
entities.py: not part of the features mode; not run here

## FAIL lines, with the 3 lines after each
```
  FAIL #1523 class check: every learner feeder in coordinator.py consults the freeze or carries a disposition, and no disposition is stale  [undispositioned []; stale ['_apply_split']; feeders 30]
  ok   R11-OUTSIDE-ROOMS-3B: a 3 K lift under a 0.5 K half band reads a room_lift push of 1 (clipped), the comfort push against the unlifted floor 1 (clipped); null control, the lift is 6 half bands unclipped
  ok   R11-OUTSIDE-ROOMS-3B null control: room_lifts None gives the five pre-3B codes and the room_lift row is absent; a zero lift array gives the same five weights byte-equal and a 0.0 room_lift; floor_limits with a zero or absent held lift, or a 0.5 K lift the band clips to zero at every step, hands back the base and no room lifts
  ok   R11-OUTSIDE-ROOMS-3B: floor_limits' margins are the P2 solve's array and its room lifts the margins less the base, and a what-if's room lifts equal the baseline's after the readings change; null control, the lift is 0.2 K (the 0.5 K day band less the 0.3 K base) once the ramp from 0 has caught up
```

## last 40 lines of the console (run.log, full text attached as run.log)
    | tree 413f7aa220c1922cb8e3a40098a1ce4a821dea23
    | tests/features.py rc 1 ok 6649 fail 1 1398 s
    |   FAIL #1523 class check: every learner feeder in coordinator.py consults the freeze or carries a disposition, and no disposition is stale  [undispositioned []; stale ['_apply_split']; feeders 30]
    |   ok   R11-OUTSIDE-ROOMS-3B: a 3 K lift under a 0.5 K half band reads a room_lift push of 1 (clipped), the comfort push against the unlifted floor 1 (clipped); null control, the lift is 6 half bands unclipped
    |   ok   R11-OUTSIDE-ROOMS-3B null control: room_lifts None gives the five pre-3B codes and the room_lift row is absent; a zero lift array gives the same five weights byte-equal and a 0.0 room_lift; floor_limits with a zero or absent held lift, or a 0.5 K lift the band clips to zero at every step, hands back the base and no room lifts
    |   ok   R11-OUTSIDE-ROOMS-3B: floor_limits' margins are the P2 solve's array and its room lifts the margins less the base, and a what-if's room lifts equal the baseline's after the readings change; null control, the lift is 0.2 K (the 0.5 K day band less the 0.3 K base) once the ramp from 0 has caught up
    |   ok   R11-OUTSIDE-ROOMS-3B: the solve's room lifts are the held floor less the floor without the lift (0.5 on the open band), 0 where the mold floor (22.0) or the ceiling clip (19 + 4.1 and 19 + 3.6 both past 22.5) covers the lift, and None without the input; the held floor is clipped to the ceiling less 0.5 (22.5) and raised to the mold floor, and with no adjustment at all is the configured band
    |   ok   R11-OUTSIDE-ROOMS-3B: the room lifts never exceed the margins that carry them (0.2 and 0 of a 0.5 K lift over margins 0.2 and 0; 0 with no margins), and a lift longer than the horizon is cut to it; null control, margins carrying the whole lift attribute 0.5
    |   ok   R11-OUTSIDE-ROOMS-3B: a margin series shorter than the horizon raises only its own steps, and a negative margin raises nothing (0.3 then 0; 0 then 0.3); null control, the same margins at full length raise both
    | 
    | -- R11-OWNER-CARD-EXTERNAL-HEAT: the binary sensors the card reads by id suffix
    |   ok   each binary sensor suffix the card derives an id from is the slug of its sensor class's en.json name (_external_heat_source, _input_problem); null control, the suffix with its last letter dropped does not match
    |   ok   a stored true where a number is declared loads as absent at each of the six loaders the P1 sweep named and at the accuracy tracker's pending leads; the numbers beside it load as stored (null control)
    |   ok   every declaration in store.DOMAINS that declares a number (a real, an int, a choice of numbers) loads a stored true as absent and in_domain refuses it; every other declaration keeps it; a numeric choice's member loads as stored; the census placed every declaration and drove each numeric kind
    |   ok   a stored energy-totals start that is empty or not text is no start; an ISO day is (D3-g03)
    |   ok   a stored sample count of 0 or exactly 2**31 is kept; -1 and 2**31 + 1 are refused (D3-g12)
    | 
    | 1 of 6488 FEATURE CHECKS FAILED
    | rc=0

DONE
