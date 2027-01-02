# Design: R13-HYBRID-SOURCE, one answer to "does the other source make the hot water now"

Base: `ec1084575a6c` (head of `handoff-wip/r13-hot-water-step-wip`). Group entry: `plan/r13`, ADR-R13-005. R13-SEAM-STEP-PASS has no branch yet: section 7 says what to
re-read. `spike/` holds the prototype, its probes and every measurement; it never merges.
Findings: #5164 (D17-s1-01), #5170 (D8-s1-03). Both reproduce on the base. WORK IN PROGRESS: numbers marked `..` are still running.

## 1. Who owns which fact

| fact | owner | who reads it |
|---|---|---|
| the source makes the hot water now, and if not, why | `hybrid_source.py`, kept in its `Observed` record, written once a cycle | the solve's parameters, the pump arbiter, the set-point advisor, the payload |
| the tank is too cold to serve the tap | `store_short_of_tap` in `thermal_model.py`, as today | the answer above, peak guard, outage hold |
| the learners may not read the tank as the pump's work | `freeze_fields` in `hybrid_source.py`, unchanged: it asks whether the source MAY heat the tank, a wider question | the learners |
| how warm the wood tank is, for the advice | the two wood probes, through `wood_mean_temperature` in `external_heat.py` | `wood_fuel.py` |
| the wood tank the solve models | `state.wood_tank_temperature`, unchanged, two-tank houses only | the solve |

One seam, hot water. The disinfection cycle stays the pump's, in `legionella.py`, unchanged.

## 2. Shape

1. **The answer**, a pure function of this cycle's readings. Yes when all hold: the option is on and offered, the source is available (today's rule), the house has a
   hot-water tank of its own, its sensor reads, the tank is at or above the hot-water minimum, and the tank is not handed back (2). Else No with one code:
   `not_asked`, today's availability codes, `shared_tank`, `tank_unread`, `tank_short`.
2. **Hand-back.** A tank under the minimum is the pump's again in the next solve. It stays the pump's until the tank rises 3 K above its coldest reading while the pump charges nothing:
   that is the source at work. An unavailable source clears the record. In memory only.
3. **One application.** `_solve_hubs` in `coordinator.py` adds `HELD_TANK` to the solve's parameters on Yes: no use, no learned target or margin, no standing loss. So the planner,
   the published tank curve, the what-if and the comparison without optimizer all follow from one line; the disinfection cycle is still planned.
4. **The arbiter reads the same answer** (`ArbiterInputs.source_heats_tank`) where it decides beside the plan: an idle step gates the tank's set-point, as a space step does, and a
   flow sweep does not stop for a tank the source heats.
5. **Shown**: `makes_hot_water` and its reason on the source's sensor, only while the option is on; one log line a change.
6. **The wood advisor** is handed the mean of its own two probes instead of the thermal state.

```mermaid
sequenceDiagram
  coordinator->>hybrid_source: note_tank (availability, tank, pump charging)
  Note over hybrid_source: Yes, or No with a reason
  coordinator->>hybrid_source: tank_fields, for the solve's parameters
  pump_arbiter->>hybrid_source: makes_hot_water, each pass
```

## 3. What goes

## 4. Measured

## 5. Refused

## 6. Sites and setups

## 7. Evidence, commits, order

## 8. What a home sees
