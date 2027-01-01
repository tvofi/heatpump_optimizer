Fix done: 51faa806ace7283fed1ef5d0ad53b10b0d581cd1

On refs/heads/handoff-wip/r13-hotfix-emitter-jump. The review said merge at a5fa9adf3dba1f848e66fa7f399e08e002a861b0; the head adds ledger files only. BODY.md and TITLE.txt are beside this file.

**State of the checks**
- Scoped gate at a5fa9adf: `GATE_SCOPE=auto GOLDEN_MODE=drift` at a5fa9adf3dba1f848e66fa7f399e08e002a861b0, rc 0: 43 scripts passed, 3 scoped out, no golden drift to claim
- `tools/pr/prepr.sh BODY.md` at the head: rc 0, scoped, code steps skipped as ordered.
- `tests/entities.py` at c858fbcd: all 3533 pass, and again in the gate at a5fa9adf. `tests/doc_claims.py` at a5fa9adf: all 493 pass.
- `tests/typing_ruler.py` is red in this box on the unmodified merge base too, 29 errors in files this diff does not touch: the box's typing interpreter holds another Home Assistant. I ran the gate and the pins with `HPO_TYPING_PYTHON` unset, so the type census is left to CI.
- Pins: 51 of 57 sites. I drove them with three scripts (`guard_pins`, `finite_boundary`, `features_model`), not with every script: a first run with all of them stood for 20 minutes on its first sites. `--max 0` passes. No mutation budget was lowered: the tool asked for none.
- Six survivors on four lines, triaged as `gap`, due 2027-01-31, named in the body. All four can be killed by a small check. I wrote none because the code was frozen; they want a follow-up.

**The questions**
1. It starts from the figure in use and converges. A house of a quarter of the nameplate goes 13.33, 5.82, 4.14, 3.71, 3.53, 3.47 and 3.42 kW after 0, 1, 2, 3, 5, 12 and 40 samples, where it gives 3.33. Each step is at most four fifths of what is left.
2. Is the sample biased low? Yes, by two faults. Hot water the plan named and nobody observed was read as no heat: repaired here. A floor warmer than the learner assumes at its first reading makes an agreeing sample read low, by about a fifth at 4 K: named, not repaired.
3. A nameplate four times too strong, first day, before any sample: the plan buys too little. One-zone radiators 19.2 kWh where 30.0 is right, the coldest moment 0.8 K lower; two floors of radiators 13.5 against 30.0 kWh, 1.2 K lower. Floors alone: no difference. This repair does not shorten that day.
4. An existing installation needs no reset. One kind of record is dropped once: a heat meter's, where no entity names the pump's mode or duty. The release note should say so.

**Who else reads the plan's split without asking whether it was observed** (named, not repaired): `heat_energy.py` `booked_dhw_share`, `served_space_alone`, `interval_space_heat_kw`; `thermal_learning.py` `_fold_cop_evidence`, `fold_flow_lift`; `emitter_learning.py` `_cycle_stop_and_refused`, where it only refuses a sample. The learner also does not ask `unplanned_charge`, so hot water the pump makes on its own while the plan says space heat makes a sample read high.

**What an agreeing sample still moves:** the radiators' figure at 30 K rises by up to 23 % after a sample taken at 10 K, because the bent law comes in with the evidence. The output at the sample's own temperature moves by 4 % at most. One synthetic plan moves with it, two floors of radiators, 13.5 to 11.4 kWh.
