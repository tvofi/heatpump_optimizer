VERDICT: INCOMPLETE (stopped)
head=029d31f42abf533b9e386fbc9485aee5531f3cd5
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
tests/features_plan.py NOT RUN (stopped mid-run; last log line reached: see ev-logs/features_plan.log)
tests/features_model.py NOT RUN
--- features_plan.log tail (last 40 lines):
    |   ok   a humidity forecast moves the published space COP only through a learned defrost derate: with one it differs from the nameplate law, without one it equals it (#4201 verdict 56ec2387; null control)
    |   ok   the COP source moves the published COP: map, learned scale and flow-priced valve each differ from the nameplate law (#4167 perturbation)
    |   heat price sub-steps: n_sub=13, max |first - mean| COP=0.1542
    |   ok   with sub-steps the published COP is the first sub-step's (#4167)
    |   ok   the published hot-water COP is the planner's own profile at the published tank trajectory (#4167)
    |   ok   no hot-water channel publishes no hot-water COP; a combi store publishes none either (#4167)
    |   ok   a throttled plan without a tank trajectory publishes no space COP, never a guessed flow (#4167)
    |   ok   a tank trajectory exactly one entry per step is enough for both channels' COPs (#4167)
    |   ok   heat price: price over COP to 3 decimals, sign kept; None on a missing price, a non-finite or non-positive COP, and past either list (#4167)
    |   ok   while the pump reads cooling every heat price is None (#4167)
    |   ok   each space and hot-water forecast row carries price over that channel's planned COP (#4167)
    |   ok   past a short price_known or pv_surplus list a row reads known and no surplus, never an error (#4167 views fold)
    |   ok   without a hot-water channel the hot-water rows' heat price is None and the space rows' is valued (#4167)
    |   ok   while the pump's mode reads cooling, no published row carries a heat price; heating mode does (#4167)
    |   ok   a step priced from the learned prior carries a heat price, marked by its row's price_known (#4167)
    |   ok   a step PV surplus covers carries the import price over its COP, not the export price (#4167)
    |   ok   a negative price gives a negative heat price (#4167)
    |   ok   a row's heat price divides the plan's unrounded price, not the row's rounded one (#4201 price_rounded_view)
    | 
    | -- D12: the published COPs over every supported install crossed with each optional COP input (#4201)
    |   ok   census precondition: every supported-install axis, control level and invariant either moves a ThermalParameters field and is crossed below, or moves none and so reaches no COP (#4201)
    |   D12 heat-price matrix: 5 install axes -> 32 installs x 5 COP sources x 2 derates x 3 humidities = 960 cells
    |   ok   in every cell each published space COP is the first COP the simulator prices that step at (#4201)
    |   ok   D12 row: humidity (ambient or forecast, against absent) moves the space COP iff a learned derate is read (not under a map declaring defrost) (#4201)
    |   ok   D12 row: a learned derate moves the space COP iff humidity is present and the law reads it (#4201)
    |   ok   D12 row: each COP source moves the space COP from the nameplate law; the curve lift only off a valve, whose tank is the flow (#4201)
    |   ok   D12 row: a throttling valve moves the space COP (#4201)
    |   ok   D12 row: humidity moves the hot-water COP iff a learned derate is read (#4201)
    |   ok   D12 row: a map or scale moves the hot-water COP; the curve lift does not, the tank is its flow (#4201)
    |   ok   D12 row: null control: a buffer tank, wood, two zones or a hot-water tank never moves the space COP (#4201)
    |   ok   D12 row: the planned tank temperature moves the space COP iff a throttling valve makes it the flow (#4201)
    |   ok   D12 row: a hot-water tank publishes a hot-water COP on every install with one, none without (#4201)
    | 
    | -- R11-MUTPIN-silent-mode: silent_mode.caps's first guard returns before the step walk
    |   ok   on each bound of the first guard caps returns None before building the step grid
    | 
    | -- R11-D0-COMBI-DHW-BREACH-PRICE: the score candidates rank on prices the walk's hot-water shortfall
    |   ok   the hot-water breach price is the cost LP's slack price on each step's gap beyond SHORTFALL_K
    |   ok   the cost LP's slack is priced by shortfall_price: free slack buys no hot water, the LP's price heats the tank
    |   ok   dhw_floor_breach_c is the worst of hot_water_gaps, clipped at zero: 0.4 K under at worst, 0.0 when held
