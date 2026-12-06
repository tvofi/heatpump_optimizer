import json, sys; sys.path.insert(0, '.'); from common import *
d = dict(id="D3-s1-69", probe="probe_0911281e.py", status="reproduced",
 v1_main="dhw_kwh_baseline=2.5056 dhw_kwh_mutant=1.9948 delta_kwh=-0.5108 null_delta_kwh=0.000000 realistic_delta_kwh=0.000000 min_price_for_separation=8000 per-kWh (identical; line at main dhw_planner.py:1453)",
 v1_outcome="reproduced, including the finder's own realistic_delta=0",
 pert="np.max -> np.min in the shortfall_price line, in memory", pert_got="2.5056 -> 1.9948 kWh only at a 100000/kWh spread", pert_got_base="same",
 v1_base="identical to main and to the finder",
 v2_got="SURVIVED D3-s1-69_0911281e: stage 1 rc=0, full gate rc=0 (3216 s, load1 1.12). Own probe (16 steps, dt 0.5 h, 55 C floor): moved=1/4 price vectors -- realistic 0.2..6.0 SEK unmoved, negative hours -0.5/+4.0 unmoved, an ore-scale peak of 4500 per kWh with one free step unmoved, only an absurd 1e5 per kWh moves (0.942723 -> 0.919638 kWh); null=0 (flat 2.0)",
 v2_load=1.12, v2_diff="none in verdict; both probes agree the separation needs a per-kWh price in the thousands, above the ore-scale peak I tried",
 attacks=attacks("SURVIVED", "SURVIVED there -- holds",
   "the price vector reaches _plan_dhw_min_cost unclamped from the price sensor, so the input is not stub-only, but separation needs price/COP above 1000*(min|p|+1): about 8000 per kWh with a free step (finder) and not reached at 4500 per kWh (mine). No SEK, EUR or ore day I can name gets there; reachable only at a price scale the integration's units do not use",
   "over every reachable price scale the mutant is behaviourally equivalent: the gap is real as a statement about the suite but has no consequence a user could meet; hygiene at most, and the honest disposition is a survivor_triage 'equivalent over the reachable domain' record or one unit pin, not a behaviour fix"),
 null={"command": "PYTHONPATH=tests/hastub python3 $HOME/rv-D3/seat/rv_v2.py D3-s1-69", "got": "null=0 (flat prices: max == min); gate NULL SURVIVED"},
 tgm="custom_components/heatpump_optimizer/dhw_planner.py:1453 (main; baseline :1559) `np.max(np.abs(prices))` -> `np.min(...)`; only a features case with a per-kWh spread in the thousands could fail",
 sev="low", seam=SEAM, cls="hygiene", vote="weaken", vsev="low",
 mdef="mutant_run verdict for the exact line edit through the full CI gate at main; probe: planned DHW kWh under price vectors from realistic to absurd")
sys.path.insert(0, ".."); import mkrow; mkrow.row(d)
