Fix review: merge d3cb080479f2160a16a0ce7a7cdfcaa0eff27a13
pending-ci: gate

Round 1 of part 1 of R12-SEAM-actuation-feedback. Range read: `5c8cf2ac..d3cb0804` only. Handoff and body refs re-read before publishing: the head has not moved, and the body (`62a4bdbe`) names it. No pull request exists, so there are no check runs to read. The orchestrator's inbox note 1 moved #4654 to part 2; the body closes #4404, #4405 and #4728 and refers to #4402, #4403, #4654 and #4747 without closing them. No `leg_level` is in this tree, so its replay on main's loop was not repeated here.

## First check: one and three zone groups

One 24 h solve each, reviewer's script, equal at base and head:

| groups | status | cost | space kWh |
|---|---|---|---|
| none | optimal | 11.254006 | 21.3064 |
| one | optimal | 16.648317 | 22.7774 |
| three, unlike, with adjacency | optimal | 10.156008 | 18.1435 |

## Finders' harnesses (`r12pre/find/D16-k2`), base and head

| run | base | head |
|---|---|---|
| `m4_freq.py`: bias; steps over plan | +6.30 %; 15 of 16 | -0.44 %; 0 of 16 |
| `m4_freq.py --null` | -0.75 %; 0 | -0.75 %; 0 |
| `m4_effect.py --cell b`: hot-water kW, starts | 0.0, 0 | 0.0, 0 |
| the same, `--tank 40` null | 1.867, 1 | 1.867, 1 |

Cell b is flat for two reasons: the fix drops the run and does not force it, and the harness configures no tank probe, so the run is never judged. The companion below, built by the reviewer on the finder's pump with a tank probe configured, was run at both ends. Hot-water / space kWh over a 90 min plan, both steps x4 unless named:

| cell | base | head |
|---|---|---|
| tank 45 | 0.00 / 0.22 | 0.00 / 1.59 |
| tank 45, combined mode left standing | 0.00 / 0.22 | 0.00 / 1.59 |
| tank 45, no mode select | 0.00 / 0.22 | 0.00 / 1.59 |
| tank 45, no probe | 0.00 / 0.22 | 0.00 / 0.22 |
| null: tank 40 | 0.73 / 0.22 | 0.73 / 0.22 |
| null: space only | 0.00 / 1.59 | 0.00 / 1.59 |
| tank falling through 43 before the run | 1.83 / 0.22 | 1.83 / 0.22 |

The frequency crossing, on about 24,000 random targets over random evidenced maps, non-monotone and gapped ones included: no answer outside the entity's range and none off the line joining the mids at the head; 6,585 off it at the base.

## Mutation proof

16 mutants of the reviewer's own, 16 killed. 14 ran on the whole of `tests/features_actuation.py`: the step gap, the under-way and unread terms, the lead mode, the arbiter's pass, `served_kw`, the ledger's dropped flag, the boost and disinfection exits, `forget_closed`, a closed run's draw in the solve, the charge flag's class term, the watchdog's and the target's reader. 2 ran on the frequency section of `tests/features_plan.py` alone, taken verbatim with the script's header: the interpolation, and #4728's warm-up mean.

## What else was checked

- Charge flag, the design verdict's item dr-12: an open run with evidence of no charge gives True only on a running class in a hot-water or combined mode; the other seven of nine cells read False.
- `served_kw` answers the same on repeated reads, and gives the whole draw with duty Off or Observe, with no plan and outside the plan.
- Step 16: a dropped run ends without a person. The tank is judged again at each step and an unread probe opens the run; `tests/features_actuation.py` drives closed, closed, open.
- The class: the approved design's rule names the readers. The writers on the arbiter's pass, the lead mode and the frequency path all take the effective plan. The power switch's step tick, supply hold and early cut-off stay on the booked plan, which the body states.
- `pump_slots.py`: the five moved bodies are the same as at the base by syntax tree, but for names and `observed`'s arguments.
- At the head: `features_actuation.py`, `features_plan.py`, `features_surface.py`, `guard_pins.py`, `structure.py`, `finite_boundary.py`, `doc_claims.py` and `typing_ruler.py` pass. `golden.py` in drift mode against the base: no unclaimed drift, no stale fixture, 57 scenarios.
- `harness_headers.py` fails the same 4 of 119 at both ends.
- `entities.py` was cut at 1500 s at both ends, before its summary. Seen at the head: the missing `zone_learning.py` map line, the unpinned-site cap (1129 at the base, 1176 here) and two feature spans outside their home. The first two are also in the base's log. The base's run ended before the third; both spans it names belong to other groups. The body's count of 8 was not re-derived.
- `VERSION`, the manifest, the notes and the golden directory are untouched. No added line publishes a local path.

Not run: `tests/features.py` in full, `env_drift.py --all`, `tests/dst_checks.py`, `tests/stress.py` and the architecture score. They are left to CI.

## Notes

- Note: merge-conflict: `git merge-tree` against main at the time of writing conflicts in `tests/structure.py`. This range does not touch that file; the base alone conflicts there, and so does the present tip of `handoff-wip/r12-batch-d-next` (`e7394078`). It is batch D's to resolve before this part can be merged.
Carry: R12-SEAM-actuation-feedback
- Note: class-rule: the body names no enumeration rule. The approved design note carries it, as a grep with a table of sites.
Carry: dismissed: the approved design holds the rule
- Note: extra-start: with no mode select and a 4 kW hot-water draw on a tank starting at 44, the head makes 3 hot-water starts against 2 and ends at 42.0 against 43.2 degrees, with 0.54 kWh more space heat. One cell, on a synthetic pump; the cause was not traced.
Carry: R12-SEAM-actuation-feedback
