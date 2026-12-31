# Carry: part of SIMPLIFY-P11 is still in the code
Group: R13-INTAKE-R12-RESIDUE. R12-SIMPLIFY-P11 is recorded as done and does not name it.
Carry: R13-INTAKE-R12-RESIDUE

What is missing: d8302df5c8 ("the plant model's idle tests, unused defaults and second copies go") is in main's history, but 28 of the 108 distinct product lines it removed stand on main 1a7fac2950. Most never left main's own line: merges kept the old side. Two came back with #5033: the `tank_law` arm (thermal_model.py:3279) and the second `pump_max_outlet_c` test (3217, 3597). It is the same thing that happened to P09 (R12-SIMPLIFY-P09 carry 0).
Still there: `capacity_kwh_per_c` passed through heat_energy.py (338, 355, 588 and on) and coordinator.py:7094; the `tank_law` arm; `self.frequency or "frequency" in self.writes or ...` (thermal_model.py:1477); `zones or ["upper_zone"]` (process_plant.py:246).
Not part of it: the away fallback (away.py:367, 647, 654) was put back on purpose by 0e053a14a9 "restore away setback fallback".

Worth: less code, no behaviour. Before re-applying: #5033 changed the store, so read each removal again. Control: plans byte-identical, structure budgets down.
Source: d8302df5c8; also in tag `archive/handoff/r12-carry-text-strings-dev` (or the branch), 19231fa2a1. Lines: method/removed-but-on-main.txt.
