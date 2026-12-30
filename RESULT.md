# RESULT: ciproxy-brc-820242c6-features-plan

head=820242c65bb0f6e8631a0d9b985768e3d2442776
target=820242c65bb0f6e8631a0d9b985768e3d2442776
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=541474eda5339147295584fd79615d2a54bb2380

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_plan.py rc=1 (88 s, logs/000.log)

    the last lines:
    |   ok   the store program keeps a store that coasts exactly onto its floor bound (the floor less the tolerance, plus the margin) in its cell and coasts through the first step; a first floor one float higher leaves the coast outside and the program charges on the first step
    |   ok   the store program's grid ends at its top knot: a store a combi flux carries one cell past it has no plan, and the same store carried onto the top knot plans
    |   ok   a space plan under zero commits as no space plan: under the program's dear early charge it hides no start, and the plan that ships is the one that ships with a zero space plan, not the early charge (which the acceptance passes)
    |   ok   the store program keeps a charge that ends exactly on its charge bound (the ceiling less the margin, plus the tolerance) in its cell: on 5-minute steps a floor-level charge onto step 0's bound starts the plan at step 0, where the fill to the ceiling sits under the floor; a ceiling one float
    |   ok   the store program's ceiling is the higher of the maximum and the uncommitted plan's own walk: a plan charging steps 0-2 at the run power past a 55 degC maximum ships exactly that plan
    |   ok   commit_charges ships the plan given, unwalked and with the store program unasked, for a store with no capacity and for a plan that charges nowhere; the same rig with a plan that charges walks it and asks
    |   ok   a solve that prices a stop commits both descents and ships the lower: on the duty-cycle days at 2 and -1 degC every commit call scores one committed plan per descent and ships the one that scores lowest
    |   ok   and the choice is live: on some commit call the unpriced descent's committed plan scores below the operand's, so shipping the first descent's plan would ship the higher
    | 
    | -- R11-OUTSIDE-START-APPROACH: a run's first steps draw what the pump draws (Bankaifan, comment 6944433306 on #3670)
    |   ok   approach learner: zero evidence and two runs (bins under MIN_COUNT) read no approach; five series-D runs read an entry whose energy over the floor is series D's within one bin, and series H's ramp
    |   ok   approach learner folds nothing from a frozen, a distorted or a defrost interval, nor an entry asked above the floor (a higher ask draws more by asking more)
    |   ok   a stored approach round-trips, a bad cell costs only that cell, and a changed configured range drops it
    |   ok   after a gap the live run's age is unknown and no entry sample is folded across it
    |   ok   approach learner boundaries: three runs read a profile; an ask at the tolerance's edge is an entry sample; a draw at standby is no ramp sample; an interval one interval after the last is no gap; a gap in a live run reads its age unknown; the last covered bin is inside and the next is not
    |   ok   the first pause interval after a space run folds a ramp sample and no idle reading; after a pause (null control) the same interval is an idle reading and no ramp sample
    |   ok   runs.received: a 15-minute run from off takes the mean of the first three bins, the pause after it the ramp's share; unknown age books nothing; no approach is the shipped array itself
    |   ok   a charge before a space run leaves the run an entry while the combined draw starts once
    |   ok   runs.received of a batch is the one-row answer per row, bit for bit, the live age continued at step 0
    |   ok   approach clock: a stamp one float step before a bin's edge reads into that bin; the age at the entry instant is 0.0; a stored live run without its entry stamp reads not running
    |   ok   approach profile: the entry spans two hours and the ramp fifteen minutes, a bin keeps its latest nine samples, a stored 0.0 cell is kept and a negative one dropped
    |   ok   approach levels: a bin at the tolerance's edge ends the entry and the ramp (null: one above reads a level each); a zero floor and no profile read none
    |   ok   a charge right after a space run folds no ramp sample; the same interval asking nothing does
    |   ok   runs.received: an entry with no ramp is read; a level above the entry's stays shipped; a step at the running rule's draw is no entry (null: above it is); a step whose hot water fills p_max stays shipped; an entry bin under the level adds no energy
    |   ok   solve_approach: none without a window or under another configured range (null: its own reads one); an entry with no ramp learned is read; an empty or absent published schedule is returned as it is
    |   ok   the true objective's received draw is runs.received of the shipped plan; a descent and no approach receive the shipped array itself
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (space-only solve)
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (hot-water solve)
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (combi hot-water store)
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (buffer tank behind a valve)
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (two zones behind a mixing valve)
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (secondary heat: a wood tank beside two zones)
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (on/off pump, min == max)
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (duty-cycle reading: no start price, levels unclamped)
    |   ok   the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (each descent arm under a priced stop, branch_descents=True)
    | Traceback (most recent call last):
    |   File "./tests/features_plan.py", line 3311, in <module>
    |     _sa_exo = _sa_om._at_exo
    |               ^^^^^^^^^^^^^^
    | AttributeError: module 'heatpump_optimizer.optimizer' has no attribute '_at_exo'
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_plan.py rc=1: AttributeError: module 'heatpump_optimizer.optimizer' has no attribute '_at_exo'
VERDICT: INCOMPLETE
