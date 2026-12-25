VERDICT: NOT RUN
head=3c0fa55666cd8d087458a947e388cb49fca6c7be
target=ciproxy/nzone-config-flow-3c0fa556
tree=e16f16cbad7290a11a3a3d4c54a0ade5e6f5e55d

## Planned commands (rc, seconds)
- tests/config_flow_steps.py rc=0 35s
- tests/features.py rc=0 1097s (24 tracebacks inside a passing run: AttributeError '_T1DictStore' has no 'async_wait_for_read', line 5985)
- tests/features_actuation.py rc=0 72s (3 tracebacks in a passing run: RuntimeError no plan, line 567)
- tests/features_inputs.py rc=0 46s
- tests/features_model.py rc=0 124s
- tests/features_plan.py rc=1 727s
- tests/features_surface.py rc=0 96s (1 traceback in a passing run: OSError disk full, line 31)
- tests/entities.py rc=1 1397s
- HA 2026.12.3 start, ONE zone group: NOT RUN
- HA 2026.12.3 start, THREE zone groups: NOT RUN

NOT RUN reason (HA starts): tests/nightly_ha.py has only the default and two-zone+DHW seeds, none with one or three zone groups, so no seed for the required starts exists. libturbojpeg0 did not install (apt rc=100 after apt-get update). A venv with homeassistant==2026.12.3 installed (rc=0) at <host> Python 3.14.7.

## Real FAIL lines (with 3 lines after)
    | features_plan.log:132
    |   FAIL combi: the exchange's rounds build with a planner handed no runs to commit, the same number and the same last plan as the same exchange with no ChargeRuns at all; that one and an unengaged solve make no committed build, an engaged one makes one, after the rounds  [rounds 0 and 4, committed builds 1]
    |   ok   combi: the committed build ships where the store under its own flux holds what the last round's plan held, with no step under the floor but a charge's last; refused (the slack taken away), the last round's plan ships, as it does with no ChargeRuns
    |   ok   a suppression takes a committed charge whole or leaves it whole: the charge it would cut before its tail stays (no lone step under the floor), the one it covers goes, and the steps outside any charge stay suppressed; on a solve that plans no runs the mask is returned as it is, which leaves the tail alone (the control)
    |   ok   the store program's grid is 0.25 K, its COP table 1 K and its margin 0.02 K, and the commit's and the combi exchange's tolerances are the planners' 0.05 K (design choices, pinned by value)
    | features_plan.log:140
    |   FAIL combi: the exchange leaves its rounds when a round's plan repeats the one before: a build that repeats stops short of the cap, one that alternates runs to it  [repeating 2, alternating 4 of 12]
    |   ok   from a pause the kernel tells a running and a pausing action their cells were not running, and tells the cell rule which arrival is in a run
    |   ok   the shortest run and the shortest pause are held apart: with a two-step pause at a one-step run, every pause between two committed charges is two steps or more, the plan charges on its first step (the compressor runs, so that is no start and waits for no pause), and its charges hold the floors
    |   ok   while the compressor runs the store program enters on a run: a tank the first step's draw takes under its floor is charged on that step where the pump would start no charge there, and from a pause the same program has no plan; with every start allowed both enter to the same plan

## entities.py: summary '1 of 3342 ENTITY CHECKS FAILED'
The log has 58 indented 'FAIL a<N>:' / 'FAIL hb:' lines, which are planted controls. The one non-control FAIL line found is at line 3502:
    |   FAIL the unpinned total may only fall: the recorded cap holds at this head and refuses growth  [(head passes, one more site, cap raised, cap removed) -> ['1569 unpinned site(s) against max_unpinned_sites=779: pin or triage the excess', True, True, True]]
    |   ok   the drain plan deals whole anchors by their charged sweep under each shard's budget; a plan of another head or shard count is refused (the draw falls back to drain_pool)
    |   ok   mutation-ledger-push applies a drained slice once, and on a moved main only the pins whose killer still reaches the mutated module
    |   ok   mutation-ledger-push lands a drained slice on a main whose merges touched every killer's closure, and drops only the pins whose site or driver the head lost
This is the likely failing check, identified by elimination; it is not confirmed as the single failing check.

## Tracebacks in rc=1 logs (last 40 lines of features_plan.log)
    |   ok   past the end of a short list a price, a space power and a hot-water power each count as 0, never an error
    |   ok   a plan with no step publishes two empty plans and an empty schedule
    |   ok   the coordinator hands over its own step, plant, tank record, running action and cooling mode
    |   ok   a payload with no solve carries a solved one's keys, why_now aside, each inert but the running action's hot water
    |   ok   D9-s2-01: a solved payload at the default horizon is under 50,000 bytes and carries each planned step's time once
    |   ok   D9-s2-01: the horizon's columns are the declared ones and each is as long as the plan
    |   ok   D9-s2-01: a plan with no hot water publishes no hot-water schedule row, and 0.0 kW in the schedule
    |   ok   D9-s2-01: a hot-water plan with no tank temperature publishes every schedule row, at 0.0 degrees
    |   ok   D9-s2-01: the schedule ends with its shortest series, and a plan shorter than its steps raises nowhere
    |   ok   D9-s2-01: the diagnostics count the plan's steps for each channel, and none before a plan
    |   ok   D9-s2-01: before a plan the four row lists are empty
    |   ok   loading the published plan loads neither Home Assistant, the coordinator, the accuracy record nor the solver; loading the solver is seen by the same reading
    | 
    | -- R12-SEAM-solver-tank-credit: a tank's heat is priced over its span, the reference opens settled
    |   ok   a price spread that pays for storage still charges a valved house's tank, and a flat price does not
    |   ok   where a two-floor reference opens moves the published saving and no start or step of the plan (hot water False)
    |   ok   where a two-floor reference opens moves the published saving and no start or step of the plan (hot water True)
    |   ok   a two-floor held state reads the first step's weather alone, a quarter hour by default, its room the floors' area mean
    |   ok   a held-start solve of a two-floor house starts from its settled floors
    |   ok   null: a one-zone house, and a two-floor house needing no heat, hold the level state bit for bit
    |   ok   a two-floor house needing under a kilowatt still opens settled
    |   ok   the hot-water tank settles at what charging it cost, a credit and a charge alike
    |   ok   the buffer settles over its span up to its cap, between whole degrees too
    |   ok   null: a tank too small to plan around keeps the COP of its cap
    |   ok   the span price is the integral of 1 / COP: exact where 1 / COP is linear, signed, zero on no span
    | 
    | -- R12-SEAM-solver-tank-credit: a combi store serves the hot water wherever a plan can
    |   ok   a serving arm runs from the entry state and the shipped plan on a combi store that misses any hot water, a second that solves again only where a miss is left; the lowest ships and leaves its state
    |   ok   a plan the serving arm already made runs only the arm that solves again, and none where it serves
    |   ok   the space solve's shortfall is every kelvin under the requirement at the ranking's price, no dead band; the initial tank and a warmer step pay nothing; none asked, none priced
    | Traceback (most recent call last):
    |   File "<host> line 10718, in <module>
    |     _cbs_ex = [_cbs_exchange(m, None) for m in ((9.0, 5.0, 1.0, 3.0), (0.0, 5.0, 1.0, 3.0), (2.0, 2.0, 2.0, 2.0))]
    |                ~~~~~~~~~~~~~^^^^^^^^^
    |   File "<host> line 10708, in _cbs_exchange
    |     got = _dsp_om._combi_flux_exchange(opt, mock.MagicMock(dt=0.25), planner, zero, zero.copy(), zero, 5.0)
    |   File "<host> line 1978, in _combi_flux_exchange
    |     levels.builds = planner.builds
    |                     ^^^^^^^^^^^^^^
    | AttributeError: 'types.SimpleNamespace' object has no attribute 'builds'
