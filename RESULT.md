Fix review: changes needed 4bbe6752f735c4e1531e7dbe134be206fa5a876a
STATUS: complete

Review of batch L1 at 4bbe6752f735c4e1531e7dbe134be206fa5a876a against base 5f85c2f1743fcf3e5db7ce83e10010721040c5d1. First review round by this seat.
The branch tip has since moved to 1412aaae3da973f0147832bb3f1ff2ea20026a6b; that range changes only tools/audit/seat/closeout.py, so every number here stands for it.
Paths below are relative to custom_components/heatpump_optimizer/ unless they start with tests/, docs/ or dev/. Harnesses are this reviewer's own, in harness/; run them from a checkout.

## Findings, worst first

### 1. BLOCK. In a direct-slab combi house every attempt that ends without credit now waits a whole interval, whatever ended it
legionella.py:840 (`_retry_hours`). The new term is a property of the house, not of the attempt. The 24 h retry exists because one cut-off attempt used to push the next a week out (comment at legionella.py:59-64).
Same guard, 7-day interval, base then head, hours until the cycle is due again:

| how the cycle ended | base | head | other three houses, both trees |
|---|---|---|---|
| store reached 60.2 C, the hold not credited | 24 | 168 | 24 |
| plan moved on before the hold was shown | 24 | 168 | 24 |
| still warming at the time bound | 24 | 168 | 24 |
| tank probe silent | 24 | 168 | 24 |
| pump's own programme switched off | 22.8 | 166.8 | 22.8 |
| tank stalled, or outlet setting too low | 166.8 | 166.8 | 166.8 |

The first row proves this piping can reach 60 C, and still loses six days. The two endings that do show a tank that cannot get there (last row) already waited a whole interval on base.
So a house where the cycle worked before is served later after any passing fault. The group's NOTE 2 item 4 limits the longer spacing to a cycle "the plan's own walk cannot complete".
See: `python3 harness/endings.py` in each tree; endings-base.txt and endings-head.txt.
Carry: R12-OWNER-DISINFECTION-CYCLE

### 2. BLOCK. The new notice appears where the piping is not the cause, and not where it is
legionella.py:789-790. A real plan was solved for the direct-slab combi houses and followed by the real guard, the tank doing what the plan says, at -10, 5, 18 and 28 C outdoors:
- 300 l and 500 l, outlet setting 50 C: the piping notice, in all 8 runs. The 50 C setting alone makes 60 C impossible, and the same setting stops the combi house with no direct slab at 50.0 C. The advice that helps, to raise the setting (`_max_outlet`), is replaced.
- 400 l, outlet setting 65 C, where the setting is not the limit: the old generic notice, in all 4 runs. No plan of any direct-slab combi house shows the hold (`cycle_shown` False in all 22 solves), so the ending is `unshown`, which the new line excludes. NOTE 2 item 2 (say 60 C is out of reach in this piping, and why) is not met for the house it was written for.
- A cycle cut off by a fault or a blocked hour also gets the piping notice, which says it is tried again "after a whole interval"; it is due at once (-0.5 h in endings-head.txt).
See: `python3 harness/end_to_end.py 18`; end_to_end.txt, plans.txt.
Carry: R12-OWNER-DISINFECTION-CYCLE

### 3. BLOCK. Two existing notices are now untrue in this house, in strings.json and all six languages
`dhw_legionella_unreachable` says "retried about a day later" and `_programme_off` says "tried again in about a day". On head both wait 168 h. The first is the one the 65 C house gets. The log lines "will be retried within a day" (running_cycle.py:182-194) are untrue there too. Curing finding 1 cures the programme and log lines.
Carry: R12-OWNER-DISINFECTION-CYCLE

### 4. BLOCK. Three of the four new `unsettled_caps` checks fail on the clean head
tests/structure.py:8211-8231. `unsettled_row_self_check()` returns 101 checks with swaps 1, 2 and 4 red; on base 97 checks, none red. tests/entities.py reads them and goes red: "the structure ratchet's unsettled-row rules hold in real repositories [101 rules driven, 3 broken]"; the same check is ok on base.
tests/structure.py never calls this function, which is why its own run is green.
They also do not do what the carry asks (each swap red). Fifteen variants run: the control, and the 14 swaps of the original review (probe/pre-4849-7da06270). Nine of the swaps give exactly the control's result: PR-local measured at line; landing traced from line; landed ancestor of line; repair measured at line; repair measured at upstream; raise read against line's number; main settled on upstream; once settled on upstream; once walk to upstream. The other five were already caught by older checks.
Swap 3 cannot fail unless the call raises: it asserts only that the result is a RowCaps. By reading, not proved: the checks run while REPO_ROOT is the "unrelated history" repository and the table is outside it, so `unsettled_caps` answers with an empty result.
See: `python3 harness/swaps_at_head.py <checkout>`; swaps-head.txt.
Carry: R12-LEDGERED-SURVIVORS

### 5. BLOCK. The new legionella tests hide findings 1 and 2
tests/features_dhw.py:3855 (`_r12_dsc_run`) uses a rig whose plan always shows the hold (`shown = True`), which no real plan of these houses did. Two of its three "failing houses" have outlet setting 50 C, so the check pins the wrong notice. Its null control reads `_retry_hours()` after a credit, where the retry is not used, and pins 168 h for a house that reaches 60 C. tests/guard_pins.py checks the retry with no attempt recorded. A row per ending is owed, with a plan that does not show the hold.
Carry: R12-OWNER-DISINFECTION-CYCLE

### 6. BLOCK. The architecture.md edit breaks three checks of tests/entities.py
docs/architecture.md:390-392 takes `currency` out of the named set and rewrites "No module outside that set touches it". On head these are red, on base ok: "architecture.md's HA boundary names exactly the module-level importers", "... function-level touchers are the tree's", "... HA-free remainder is the tree's". tests/entities.py:1318 looks for the old sentence word for word, and its count of modules that touch homeassistant is 52 against 51 named: it still counts currency.py. The new sentence is true; the check and the sentence have to move together.
These three and finding 4's are the only red checks of entities.py that head has and base has not, in all output up to the moment of writing (its self-tests print planted FAIL lines, alike on both trees). Both runs had passed these checks but not ended.
Carry: R12-OWNER-STATELESS-DOCS

## Notes

- Structure budget: no number in a budget file is raised. But legionella.py:787 joins a three-line signature into one 131-character line, and that is what fits the batch under the cap: put back on three lines, tests/structure.py fails with `class_excess_loc 14730 > 14728 (+2)`. A line saved by reformatting improves nothing; pay with the code (finding 1's cure removes some).
  Carry: R12-OWNER-DISINFECTION-CYCLE
- dev/audit/rounds/round4/D6/claims.json and claims.md record C35 and C36 as false (currency.py). The script at this head gives true for both. Re-run and commit.
  Carry: R12-OWNER-STATELESS-DOCS
- The feedback-P2 check (tests/features_actuation.py) adds a pin with no production change; it is not a test that failed first. It passes, 1 start in each of four cells. No mutant was run against it.
  Carry: R12-SEAM-actuation-feedback-P2

## What held

- Can the run start where it must not, never end, or overheat a slab or room? The diff changes only the retry spacing and the notice, not the start test, the time bound, the stall rule or the plan. Three null houses (combi without a direct slab, direct slab with its own tank, radiators) are byte-identical to base in all ten endings.
- Boost expiry: boost.py and the actuation code are unchanged. Driven anyway: on 1 s before the end, expired at the end and 1 s after, for boost and block; restored in mid-window, dropped at its end; a window exactly one length ahead is left alone, 1 s more is clamped.
- Tests against their fix, each put back out in its own tree: the retry term (guard_pins and features_dhw red), the notice (guard_pins and features_dhw red), `_best_runs` reading one end (guard_pins red, by the new check and an older one), boost `>` to `>=` (features_actuation red, "#4481 (control)"), so the move to killed_by is right.
- r11_honest_starts_runs_mutants.json: 13 entries matched no code on base, 0 of 51 on head.
- guard_pins 1031, features_actuation 738, features_dhw 254 and tests/structure.py pass at the head.
- Texts: the four changed strings are changed alike in all six languages with their placeholders. True against the code: the set-point "or the tank temperature plus the pump's start hysteresis if that is lower", the currency label comment, the timestamp matching comment, the architecture sentence on currency.py, the heavy-day sensor after one draw, the cost totals on measured draw, the tank loss for two zones only (one zone 45.0 C after 6 h, two zones 44.04 C).

## Not covered

- No independent plant: the tank in finding 2 follows the plan's own walk. Rooms and slab temperatures under a running cycle were not compared, since the plan code is unchanged.
- A held Off and a late or missing feedback were not driven afresh; that code is unchanged and its suite passes.
- The evening-coasting sentence, the "twenty-six" settings pages, the wood-heat caption and the wood-probe "(top or bottom)" label were not verified against the code.
- Translations were read by a helper for meaning, not by a native reader, and topology.py's new labels were not compared across languages.
- env_drift, the scoped gate and CI's checks were not run or read. The known reds named in the brief were left alone.
- Helpers (cheap read-only agents) located code and compared texts; every figure in the findings was run by this seat.
