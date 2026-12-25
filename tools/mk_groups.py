"""The judgement per group, as groups.json. The numbers are of measured.txt (summarise.py) unless a commit is named."""
import json

G = {}


def g(key, serves, reason, term, effect, without, rule, verdict):
    G[key] = dict(serves=serves, reason=reason, term=term, effect=effect, without=without, general_rule=rule, verdict=verdict)


NOGROUP = "no install yet: no flow step, option or service writes zone_groups (const.py:63 is only read, entry_config.py:100-122)"
g("S1", "two floors, space only", "measured budget", "regret", "without it +0.85 % on t_typ_cold (null 0.03 %; cost 57.49 to 58.58) and +0.46 % on t_extreme_cold (null 0.01 %); four rows inside the null. With the groups' rule instead +0.40 and +0.08 %", "two rows of six ship a plan 0.5 and 0.9 % worse by the objective",
  "the one continuation rule for every house of several zones (see S2)", "KEEP")
g("S2", NOGROUP, "measured budget", "regret", "with the floors' rule in its place: -1.06, -0.20, -1.07, -0.13 % objective and 11 to 22 % fewer batch rows on the four groups rows; null 0.55, 0.04, 0.29, 0.19 %", "groups rows 0 to 1.1 % worse with no continuation at all; 0.2 to 1.1 % BETTER with the floors' rule",
  "_with_continuation for groups too: the K-th-part price, its scale field and its run_once workaround go", "MERGE")
g("S5", "two floors and zone groups", "none found", "regret", "-0.03 to 0.00 % on five of six two-floor rows bar -0.05 on t_shoulder, +0.75 % on t_typ_cold_captariff against a null of 0.82 %; -0.11 to +0.06 % on four groups rows", "nothing: every row inside or beside its null spread, the largest inside it",
  "the starts anchor on the booked reference, as in one zone", "REMOVE")
g("S6", "one zone", "none found", "none", "360 of 360 points equal to the bit once the caller has clamped at 0 (probe_forms)", "nothing",
  "thermostat_demand_kw at one zone as at several", "REMOVE")
g("Z3", "one zone", "none found", "none", "63 of 360 points differ, by 4e-16 kW (probe_forms)", "nothing but the last bit of a golden float",
  "one order of the two gains", "REMOVE")
g("Z4", "two floors", "none found", "operation (a published history)", "not measured", "the published shortfall of a two-floor house would count its upper floor too",
  "judge every zone, as with groups; the published history changes once", "UNPROVEN")
g("Z1", "every house: one zone, two floors, groups", "physics", "generality", "replaces the two-floor formulas; 6 two-floor and 2 one-zone rows solve", "each formula stands once per layout",
  "is the general rule", "KEEP")
g("Z2", NOGROUP, "user setting", "generality", "0 on every install the configuration flow can complete at this head", "nothing today; groups cannot be planned once a flow step stores them",
  "none simpler found; it owes the flow step that makes it reachable, and rows in the population", "UNPROVEN")
g("Z5", "every house with a space pump or power guard", "actuator or data safety", "operation", "one list of (temperature, floor) replaces a floor and a separate zone list at four sites", "each rail judges the zones by its own rule",
  "is the general rule", "KEEP")
g("R1", "two floors behind one pump", "physics", "regret (the published saving, not the plan)", "the saving moves by up to 3.5 of 149.8 (t_extreme_cold; null 0.04), 0.30 of 8.23 on a flat price; the plan is the same to the bit", "the saving is booked against a start no pump can hold",
  "one settling for floors and groups", "KEEP")
g("R2", NOGROUP, "physics", "regret (the published saving, not the plan)", "the saving moves 6.04 to 7.01 on g2_slab_flat_mild and by 0.3 to 0.4 on two more; the plan is the same", "as R1 for groups", "settled_floors over the zone table alone, its nzone branch gone", "UNPROVEN")
g("R3", "a buffer or hot-water tank whose COP falls with its temperature", "physics", "regret", "at the cap's COP t_narrow_mild_valve750 costs 47.33 in place of 29.66 and saves 13.10 in place of 14.24 (null 0.02); t_extreme_cold_valve750 is unchanged in cost. The branch for a small tank: no digit moves on t_typ_cold_smalltank", "a tank's deficit priced at its dearest kelvin",
  "one integral for every tank; the branch for a tank too small to plan around, and the `!= cop` tests that only keep old bits, go", "KEEP")
g("S3", "every solve with two starts or more", "measured budget", "D9: solve time", "no plan moves. Best of three, side by side against one by one: 14.7 against 19.0 s (c_flat), 14.4 against 19.7 (g3), 5.4 against 6.0 (t_extreme_cold), 1.0 against 1.2 (s_typ); 4.2 against 4.1 on t_captariff", "each start pays the batch's fixed cost alone", "is general: no layout, tank or zone in it", "KEEP")
g("S4", "installs with a capacity tariff", "measured budget", "D9: solve time", "no plan moves. t_typ_cold_captariff: best of five 4.2 against 4.7 s, median 4.5 against 5.8", "the peak charge reads 26 weight sums a batch in place of 14 (commit 31ffeb27d)", "none simpler found: the answer is the scalar's to the bit", "KEEP")
g("W1", "every solve with hot water; the hits are in the combi repair", "measured budget", "D9: solve time", "work only, no plan changes by construction (the key holds every input)", "each round of an exchange or repair rebuilds the same hot-water plan",
  "one memo by inputs for builds and descents", "KEEP")
g("M1", "every install", "none needed", "none", "0: moved, renamed or respelled lines, no rule of their own", "-", "two_floors names in one place what each site asked", "KEEP")
g("U1", "the card's what-if with a stored hot-water minimum over the limit", "user setting", "operation (the text a person reads)", "0 on the plan", "the panel would not say that it lowered the minimum",
  "d1 (2a8916ad) already has another form of it; the join decides", "MERGE")
C = "a combi store"
SAF = "actuator or data safety"
g("C1", C, "user setting", "operation: the user's hot-water limit", "without it 58.3, 60.0 and 57.7 C at a 55 C limit (c_over_limit, c_shoulder, c_cycledue_6kw); with it 55.0. Objective 0 to 1.6 %, inside or near the null",
  "the pump charges the store past the limit the user set", "one pass over the joint walk that takes off what the store may not hold, for both sides (C1 and C2 each walk it for themselves)", "KEEP")
g("C2", C, "physics", "regret", "objective without it +19.0, +30.8, +31.1, +42.2 and +18.8 % on five of ten rows; cost 58.0 against 69.7 on c_flat (null 0.002 of 75.8)",
  "the plan pays for heat a full store refuses", "as C1; the same pass for a separate tank would make every round sound and end C3's two rules", "KEEP")
g("C3", "a combi store; a separate tank keeps the old rule beside it", "measured budget", "operation: missed hot water; D9: solve time",
  "with the separate tank's rule: 3.17 kelvin-hours of miss against 0.00 on c_flat, 0.1 to 1.5 more on four rows; 1.3 to 2.0 times the batch rows on five; +4.3 % on c_quiet_b",
  "a later round can miss hot water an earlier one served", "best round ships and the first without gain is the last, for every tank, once C2's pass covers a separate tank; the separate rows here enter no round, so that half is not measured", "KEEP")
g("C4", C, "physics", "regret", "+18.6 and +21.6 % (c_quiet, two price draws), +4.3 % (c_quiet_b), +1.2 % (c_spend); 0 on ten other rows",
  "the store is heated for nothing after the last charge: 7.8 to 14.5 kWh a day", "a start seed among the others, not a second descent of its own; not tried", "KEEP")
g("C4b", "the repair of a plan the serving arm made", "none found", "D9: solve time", "never reached: no change at 3.8, at 1.5 or without a limit on 14 rows; the repair spends 0.73 of the solve at most where it was read",
  "nothing seen; the round count already bounds the repair", "the rounds bound alone", "REMOVE")
g("C5", C, "physics", "operation: missed hot water", "without it 12 to 66 kelvin-hours of miss more a day on seven of ten rows, and +5 to +153 % objective on six",
  "hot water is missed in most windows on a cold or a cheap day", "none simpler found: the space solve does not see the requirement otherwise", "KEEP")
g("C6", C, "measured budget", "regret", "4 rounds in place of 12: +74.9 % on c_shoulder and +4.1 % on c_over_limit; -14.3 % on c_sine at the same miss, -10.2 % on c_cycle_a with 0.36 kelvin-hours more miss, -22.8 % on c_cycledue with 3.9 more; 0 on the rest. 20 rounds: -2.0 % on c_flat, 0 elsewhere", "mixed: see effect",
  "taking the round that misses least is the rule; the count 12 is not shown better than 4", "UNPROVEN")
g("C7", C, "user setting; the emitters' need: physics", "operation: the user's limit; comfort", "without the stop the store is charged to 58 to 70 C at limits of 50 and 55 on seven rows. Without the emitters' alternative a small-radiator house at -15 C and a 40 C limit goes from 607 to 1270 in objective and from 0.43 to 0.65 K under its room minimum",
  "the pump heats past the user's limit; or the rooms go cold", "none simpler; its test for a combi store is written twice over (group S6's cut takes one)", "KEEP")
g("C8", C, "physics", "operation: missed hot water", "without it 10.59 kelvin-hours of miss a day against 0.00 and 0.14 on both rows with a limit under what the tap needs; 0 on the rest",
  "the tap is short in every window at a limit of 50 C", "none simpler", "KEEP")
g("C9", C, "actuator or data safety", "operation: the disinfection cycle", "a due 60 C cycle ends at 57.8 and 58.2 C without it, at 60.0 with it (c_cycle_a, c_cycle_b, three price draws each)", "a due disinfection cycle never completes and is planned again",
  "none simpler", "KEEP")
g("C7b", "a combi store", "none found", "none", "combi_tank_active starts with that very flag (probe_forms: 0 cells differ)", "nothing", "combi_tank_active alone, at its three sites", "REMOVE")
g("R4", "a buffer tank too small to plan around", "none found", "regret (the published saving)", "no digit moves without it on the one small-tank row (30 L, three price draws)", "nothing seen", "the one integral of tank_span_per_cop", "REMOVE")
g("W1", "a solve that prices a compressor start and a learned stop", "measured budget", "D9: solve time", "not measured: no row here branches", "each arm descends again from the same start", "one memo by inputs", "UNPROVEN")
g("W2", "every solve with hot water", "none found", "D9: solve time", "no plan moves; best of three 15.8 s with, 16.3 without (c_flat, spread 1.4 s), 20.6 and 20.9 (c_shoulder)", "nothing measurable", "build it", "REMOVE")
g("W3", "every solve with hot water", "none found", "D9: solve time", "no plan moves; best of three 14.2 s both ways (c_flat), 3.5 s both ways (s_shoulder)", "nothing measurable", "walk the horizon", "REMOVE")
json.dump(G, open("ret/groups.json", "w"), indent=1)
print(len(G), "groups")
