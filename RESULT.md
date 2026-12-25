# RESULT: d2-1a1ffae6-gate-2of4

head=1a1ffae66528975692628821187f5be7e50d9f2c
target=1a1ffae66528975692628821187f5be7e50d9f2c
main=659aa761a9d82437857193287e2270798c9fe431
tree=bbab5654b6d7020ab63e604602055de208552c0e

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_inputs.py rc=1 (47 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_dhw.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/doc_claims.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/assistant.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/ha_contract.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/guard_pins.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/layout.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/arch_score_head.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/boost_drift_replay.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/closure.py selftest: NOT RUN

    FAIL combi recount (solve): the published fraction is heat_energy's rule over the space flux the last hot-water build was handed, the settled one, bitwise -- and that day's first round and its sign-flipped flux each give another fraction, so the pin tells them apart  [builds=28 published=0.496107779
    ok   combi recount: a co-optimization pass that raises after a build publishes no fraction, since the plan it returns is the pre-exchange one
    ok   combi recount null control: a separate tank carries no fraction and its published figures are bitwise one with exchange rounds and without
    
    the last lines:
    |   ok   the frequency slot is judged on the feedback sensor, as resolve_reading reads it, never on the number's echo
    |   ok   a floor return two days old clears the held value the payload and the room history take; a live one is read
    | Input heat_pump_defrost_entity (binary_sensor.d) has a last-reported stamp ahead of the host clock; treating as stale rather than age 0
    |   ok   only a live defrost flag exempts the pump from the early cut-off (D1-s2-78)
    |   ok   a clock set back by 1 min, 1 h or a day makes the plan stale no later than a steady clock does
    |   ok   null: a stamp in the past, at the clock, or absent is kept
    |   ok   a stored away target or lowest temperature that is no number, a boolean included, reads as its default where the entry is parsed, so the plan and the published floor never hold 1 degree (D7-s3-05); a setback publishes both floors
    |   ok   the evening window ending at 24:00 is the pump's from 11:00 to midnight, the morning one's otherwise
    |   ok   null: a single window, one ending before midnight and one across it keep their answers
    |   ok   a whole day is no window the registers hold: the next one that is stands, and a row of it alone is not enforced
    | Input heat_pump_capacity_limited_entity (switch.silent) has a last-reported stamp ahead of the host clock; treating as stale rather than age 0
    |   ok   a pump outside silent mode, one whose silent flag is unread and one on standby leave the configured 0.9 x 4 kW; a silent running pump's draw is the ceiling, floored at 0.6
    |   ok   the what-if's snapshot carries the silent flag the ceiling reads
    |   ok   meter unread and nothing commanded, a warming tank teaches no external heat; a meter at 0 still counts it
    |   ok   the frequency sensor answers where no meter does, the meter wins over it, and a commanded draw reads as running
    |   ok   pump_idle: a meter at the idle draw is off and above it on, then the frequency class, then a commanded draw is on; nothing measured and nothing commanded is unknown
    |   ok   a rise past what the pump can deliver is evidence with the pump unknown, and a slower one is not
    |   ok   an unknown pump is no evidence against a fire either: a rise holds it, and a tank that stops warming, or one a running pump warms, releases it
    |   ok   the coordinator hands the detector the frequency sensor's class: 0 Hz off, 60 Hz on, else unknown
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    |   ok   without Open-Meteo, or before its first answer, no step time is worked out for the overlay; with it humidity and snowfall are overlaid
    | Input house_power_entity (sensor.house) has a last-reported stamp ahead of the host clock; treating as stale rather than age 0
    |   ok   a meter event stamped ahead or three hours old on a polling meter is no reading; a live one folds, signed (#4490)
    |   ok   on each supported setup lost inputs are named and hold no value, live ones are read, and with none configured nothing is said
    | 
    | -- R12-SEAM-actuation-lifecycle: an unreadable record is told once, and a fee notice goes with its fee
    |   ok   the grid fee's notices follow the stored fee: the mode set to none (#3796)
    |   ok   the grid fee's notices follow the stored fee: no rule and no fixed fee (#3796)
    |   ok   the grid fee's notices follow the stored fee: control: a plausible fee (#3796)
    |   ok   the grid fee's notices follow the stored fee: control: the same fee (#3796)
    |   ok   an inactive fee layer reads no fee entity; control: the entity mode reads it once a series
    |   ok   a duty-switch record a newer release wrote, or one that cannot be read, is read and told once, and the learner starts from nothing without touching the file; null: a healthy one is read once and told of never (#4485)
    |   ok   the room history, which reads again each cycle, tells its unreadable version once too
    | heatpump_optimizer_al_snap_newer_duty_switch: it was saved by a newer release than this one; no migration reads it, so its loader starts afresh
    |   ok   the weekly snapshot takes no learner that stands in for an unread record; null: it takes one that was read
    |   ok   a version told once is told again after a read that landed; null: not while it stands
    | 
    | 1 of 289 FEATURE CHECKS (inputs) FAILED
NOTE the plan names no closures, no coverage, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_inputs.py rc=1: FAIL combi recount (solve): the published fraction is heat_energy's rule over the space flux the last hot-water build was handed, the settled one, bitwise -- and that day's first round and its sign-flipped flux each give a
VERDICT: INCOMPLETE
