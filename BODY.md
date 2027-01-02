R13-HELP-PAGE, step 1 of 4 (approved design 1670858cb9): a page that says why the house is cold or dear, or the pump
still. It stands in the options menu as "Why is it not as expected?" and answers as the action `troubleshoot`. 13
checks, each saying Look here, Cannot tell, Shown, Fine or Not in this house, and why. It reads only: no solve, no
recorder, nothing sent to the pump, and no AI. It stands on R13-ASSISTANT-REMOVAL, which merges first.

Release line: "New: the settings menu has a page, Why is it not as expected?, that goes through the plan, the sensors,
the pump and your own choices and says what it finds. Every member of the home can ask for the same answer with the
action troubleshoot; the names of entities and the pump's own fault text are shown to administrators only."

- Fine needs a proof: a value a start holds before its first reading proves nothing. A plan keeps which sensors were
  read when it was made (`plan_start.py`), so the two rows about the plan never go by what answers now.
- The page reads the house once (`help_page.source_of`) and works from that alone. `mixing_valve.published_view` now
  owns what the valve publishes, which pays for the page in the coordinator.
- Who sees what is decided in `viewer.py`, for this page and the three that follow.
- While updates fail no row shows a value from before the failure. Each zone group is judged by its own lowest.
- An answer is given in one of the six shipped languages, else Home Assistant's own; nothing else is looked up.
- The checks are `tests/help_checks.py`, as the design names it: it runs in seconds, and so do its mutants.

Docs: README (services table), docs/configuration.md, docs/setup.md, docs/architecture.md.

## Head

fc2b9c5826e3a16818600dc91b0724d2dd68744d

## Mutation proof

Three breaks, each with the checks of `tests/help_checks.py` that go red:

- the proof check of a Fine part switched off: "each Fine part loses Fine when any one of its proofs is taken away",
  "an unproved Fine and a row that raises are Cannot tell alone; a count of zero and a truthy flag prove nothing; the
  worst part names the row", "B7 just after a restart, before the first plan, the pump's row is not Fine";
- the lower floor no longer judged: "the 125 evidence trees get the result and code written for each", "B2 with two
  floors the figure judges the upper one: a cold lower floor is never Fine", "a plan is under its lowest from more than
  0.05 K, on the lower floor too";
- everyone an administrator: "only an administrator is one; no user reads as a member", "the troubleshoot action
  answers per entry, as a member where no user is named", "an action answers as to an administrator only where one
  called it".

`mutation_table.py --scope changed --pin-killed` against the removal's head: every new site is pinned to a check that
kills it, two type-checking guards are triaged as equivalent, and `--max 0` passes.

## Null control

`env_drift.py --all` against main c28f5f7ed9: 57 scenarios, no unclaimed drift. Every plan and payload is
byte-identical with the plan's start recorded, over the kinds of house, zones, tanks, valve modes and hot water the
fixtures cover. Only `config_flow` moves, float-free and claimed: one menu entry and one page without fields are added,
beside the removal's own.

The reviewers' cases are in `tests/help_checks.py` under their numbers (A1 to A15, B1 to B9).

## Figures

- Architecture score: dS +0.0056 IMPROVES, coord_footprint 2073 to 2065, from
  `python3 tools/audit/archscore/score.py --diff origin/main`.

## Red checks

- `tests/structure.py` (also prepr's `merged structure`) finds no breach and exits 2: three rows are better than recorded (class_excess_loc,
  max_class_loc, module_excess_loc) and wait for `python3 tests/structure.py --record`. This seat's brief rules a
  re-record out, so it is left for the merge.
- The gate ran in full at 9c6994eeeb (`MODE: FULL`, because the removal below this changes `tests/run.sh`): 1 of its
  scripts failed, `tests/structure.py`, for the reason above. After it come closures and the merge of main c28f5f7ed9;
  at this head env_drift, features_surface, config_flow_steps, features_cycle, guard_pins, cycle_lane, doc_claims,
  setup_check and help_checks were run again and pass. The rest of the gate was not, but for entities.
- `tests/entities.py` at this head: 1 of 3529, "the template arm turns the acceptance red on a template that fails its
  own contract". It is main's: dev/governance/dimensions/D16.md stands 8 tokens over its cap at c28f5f7ed9, so
  `policy_lint.mjs` answers 1 there too. This change touches no policy file. At 9c6994eeeb the script passed.
- The red history of the branch's commits was not read here.

## Forward-carry

- The page and the cold alarm judge one reading against two floors until the alarm's rule is on main.
  Carry: R13-MESSAGE-PATH
- No sensor list says that nothing steers the pump; the answer is `help_page.paths`. Carry: R13-INPUT-RANKING
- The sentence about running short of hot water leaves with the repair. Carry: R13-HOT-WATER-STEP
- Steps 2 to 4, in dev/programme/rosters/wave-r13-groups.json. Carry: R13-HELP-PAGE

## Friction

`none`

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: `none`
