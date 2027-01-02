# What a person meets: 71 findings, 30 changes
71 rows: 69 keep, 1 merge (D4-s3-07 into D4-s3-73), 1 done (D7-s3-01, PR 5063), 0 refused. Eleven changes carry 42 of the 71.
Line numbers are main at 080843615d9. "Class closed" means closed by construction, not by a list. Sizes are judgement, not measured.

## Changes that cure several

**settings-save-judge** (5; M). Owner: a pure module beside `inputs.py`, called from `_SAVES` (config_flow.py 4011 on), the wizard steps, the pre-fill save and `services.handle_assign_entity`.
One table of rules over the configuration a save would leave: who is switched off (then its fields are not judged), which companion makes a setting inert, which slot a mode needs, which two slots may not name one sensor, and the lowest plausible VAT multiplier. Each rule has a key, the field it lands on, and refuse or note.
Class: N-dead-input and P2 for every pair in the table, on every door; not for a pair nobody wrote down. A test that walks `_OPTION_FIELDS` for mode rows without a rule would catch the next one.
Files: config_flow.py, inputs.py, setup_check.py (buffer with loop_return), strings and 5 languages. Before it: setting-row-owner. Roster: none (R12-NZONE-CONFIG-FLOW carries touch the same file).
May harm: a stored pair that is refused now blocks an unrelated save. Judge only a pair the save touches, as `_prefill_errors` does (2464); use a note, not a refusal, where the setting is only inert. D15-s2-80 must allow homes where both are really one water; `slab_seed` also needs the rule for sensors already stored.

**setting-row-owner** (2; M). Owner: a pure `setting_ranges.py` (or const.py), read by config_flow, services, learners, store_schema.
Range, step and unit of a setting stand once; `option_range` moves out of config_flow.py (1989), which the learners cannot import. comfort_learning.py 44-45 goes.
Class: N-duplicated-rule for ranges. Before it: nothing. May harm: a stored learned weight above 20 is clipped at the next load, which changes a plan: say so in the notes; store_schema's domain must still accept the old value once.
Patch pB of D7-s4-02 was not read here; take its selector part in this change, the rest (sysid, defrost, name_match) alone or not at all.

**services-form-from-schema** (2; S/M). Owner: services.py schemas with the ranges above.
A test derives each number selector's bounds and each select's options from the schema, and requires a `translation_key`; services.yaml stays written by hand because Home Assistant reads the file.
Class: closed for bounds and options by the test. Files: services.yaml, strings and 5 languages (8 selectors). Before it: setting-row-owner. May harm: nothing in stored data.

**services-judge-first** (2; S). Owner: services.py. One helper: per target the configuration the call would leave, all refusals, and only then all actions; the two `_refuse_*_zone*` functions read that one view.
Class: P2 for the handlers that use the helper; a scan for a refusal after an await closes it. May harm: none known. A mode switched by the same call must still be taken (services.py 750-757).

**refusal-by-key** (1 finding, 42 sites; M). Owner: one constructor by translation key. The English sentence goes from the raise site. Closes the two-text class for errors. Check first that `str(err)` still gives the sentence on 2025.6.0, the lowest Home Assistant in hacs.json, and that logs and tests that read the English do not go blank. After services-judge-first (same lines).

**issue-lifecycle** (2; M). Owner: issues.py. A notice is always raised with its entry; unload keeps it; the next instance's first settled cycle clears a notice that is not persistent and was not raised again; `async_remove_entry` clears everything the entry held, except what another entry holds.
Class: N-uncleared-issue, closed for every notice that goes through `create_issue` (a persistent one is cleared only by recovery or removal: legionella.py 651 says nothing raises it again). Files: issues.py, __init__.py 450 and 498-520, coordinator.py 2831-2832. May harm: this reverses D6-s6-03 (`release`, a notice left up after a reload): without the clearing after the first cycle that fault returns. Holders live in memory only, so removal after a restart must read the id or the issue's data.

**entity-gate** (2; L). Owner: entity.py. A gate is one declaration (input, flag or evidence), and availability, registry default and `waiting_for` all come from it; five mixins (sensor.py 332, 394, 2366; entity.py 540, 562, 584) become one. When an options save opens a gate, entries the integration itself disabled are enabled.
Class: closed for entities with a declared gate; a test refuses an entity that can be unavailable without a reason. Files: entity.py, sensor.py, climate.py, `__init__.py`, card 14996 (the valve's missing enable row). Before it: nothing. May harm: new entities appear after an update; never touch one the user disabled. Climate must stay usable without a thermometer, a product decision.

**plan-in-force** (3; M). Owner: coordinator (`_plan_is_stale`, 5249), published once as `plan_stale` with its limit. Every plan sensor reads one "is there a plan now" answer in a shared base (`_PlanSensorBase`, sensor.py), the card reads the published verdict, `planAge`'s inference goes (card 14139-14161).
Class: N-no-expiry for everything on that base; a test walks the plan-derived entities. Files: sensor.py, plan_rows.py, card. Before the card's house (its stale mark must use this). May harm: gaps in history graphs in Off; automations that read a plan sensor in Comfort now meet "unavailable". Needs a release note.

**entity-fact-reader** (2; S). Owner: entity.py's `effective_outdoor` and `published_displace`. Sensors with an owned fact may not read its payload key; a small scan holds it. Class: P2 for the facts on the list. May harm: none known.

**gap-window-terms** (3; S/M). Owner: topology.py. One record of the measured window: energy, hours covered, price. The peak price arrives as a number or as missing; sensor.py 2885-2936 goes to topology.
Class: the double duty cannot be written when energy is passed in place of load and hours. May harm: the advisor stays silent for the first day; tests/entities.py 10330 asserts the opposite.

**prefill-one-resolver** (3; M). Owner: device_prefill.py. A role is resolved to entity, platform and the value in the model's unit, through inputs.py's own `normalize_*` (404-451); names are split into words once, and the offer stops at the first device that qualifies.
Class: missing unit scale, for every role. `_table_sources` goes. May harm: suggestions change for existing devices. `offered` has one caller (config_flow.py 2891), which asks only whether any device qualifies, so stopping early is safe.

**tibber-account** (2; S). Owner: one function that reads Tibber's answer into verdict and account. A changed account asks or refuses; `_entry_from_context` returns nothing when several entries could be meant. Whether Tibber gives a stable account id was not checked.
May harm: a user who really moved account is stopped; give that path words.

**names-from-keys** (2; S/M). Owner: settings_index.py. An error names a page through a placeholder filled from the page's own title. The two sections get keys that say what they hold. Class: stale page name, closed for placeholders. May harm: section keys may be saved in an open form or a deep link; the card's Configure buttons use page names.

**catalogue-lint** (4; S rule, M texts). Owner: one table of writing rules per language (quotes, unit spacing, ranges, form of address, words never used for a limit), checked where sentence case is (tests/entities.py 12486). Closes N-copy-style and the floor/roof words for what is in the table. Last of the string changes. Roster: R12-TEXT-product-strings and R12-TEXT-verify-strings already own these files.

**assistant-removal** (4; roster R13-ASSISTANT-REMOVAL, M). Cured by deletion, no repair before it. `zone_answers` stays for zone_flow.py; its suggestion half (199 on) goes. Services and docs go too. If the removal leaves the round, D17-s1-05 (medium) needs its own repair: it changes comfort against the page's word.

**ha-rule-record** (4; S). quality_scale.yaml says plain "done" where three rules are deliberately not met. Record each with its reason; rename only the services function. No id migration.

## Card changes (rebuild: R13-CARD-HOUSE)
The rebuild's approved style cures four outright: D4-s1-74, D4-s3-03, D4-s3-04, D4-s3-08, and D4-s3-73 in part. All of it is step 2 of house.md, which needs nothing first: ship that step early. Carried: 13. Independent: D7-s4-05, D7-s3-05, D8-s3-01. "Cured" is read from the mock-up's style, not measured.

- **card-locale** (5; L). One formatter for number, money, percent, clock and "amount with unit" (space that does not break), reading `hass.locale`. 81 lines hold toFixed, many of them geometry: split drawing from text by name, then a scan refuses toFixed in text. Closes the class. **Before the house's steps 3, 6 and 7**, which otherwise add new copies. House.md C6 chose the decimal point for the whole card: the approved pictures change, so the owner should be told. May harm: almost every golden card state moves; `textWidth` counts characters, and so stays valid.
- **card-colour-pairs** (3; M). Text and its ground always come from one switch: the chart reads only tokens, and a raw Home Assistant colour outside `CARD_TOKENS` (9182) is refused. Closes the class. Before house step 1 or in it; the mock-up's chart code writes the raw colour again.
- **card-shared-blocks** (5; M). One class each for row with value, notice, and table that scrolls inside its own frame. With step 2. Does not close a new free-standing block.
- **card-control-rule** (2; S). Size and look by element (`button, input, select` in the card), exceptions named, in place of the typed list at 9325. Closes the class. May harm: drawn sizes of small pills.
- **card-svg-frame** (2 and 1 merged; M). One frame that draws from the measured width, as the plan chart does; the rule `svg { width: 100% }` no longer hits small marks. Setup drawing with R13-SETUP-BOX-SPACE.
- **card-setup-rows** (1; S/M). With R13-SETUP-BOX-SPACE: the box takes its width from the widest row in the language.
- **card-helpers** (1; S). Patch pD, before the house.

## Single repairs
- **away-in-fixed-modes** (M, medium): the away answer is worked out per cycle, not per solve; `_fixed_mode_action` reads it. Decide with idea:pause and idea:thermostat. May harm: heat drops in Comfort where it did not before.
- **target-means-one-thing** (S text, medium): correct the field's text now; idea:thermostat then makes it true.
- **quick-setup-off-answer** (S): an answer "no" writes none of its dependents, in `derive`. Roster: R13-COMBI-QUICK-SETUP carries the same fault word for word.
- **absent-signal** (S): the detector table (notifier.py 203) names the payload key, and the loop skips an absent key. Closes the class. Auto to off to auto repeats the event too: key it on the override, or this does not cure that half.
- **finite-leaf** (S): one numpy unwrap shared by entity.py and store.py; the other differences stay, in words.
- **series-not-recorded** (S): savings_months joins the list at sensor.py 522; the base refuses a list attribute that is neither listed nor declared recorded. Check first who reads its history.
- **objective-axes** (S): belongs to the governance seam; owner's gate.

## Order
Independent and early: services-judge-first, entity-fact-reader, gap-window-terms, tibber-account, quick-setup, absent-signal, finite-leaf, series-not-recorded.
Settings: assistant-removal, setting-row-owner, settings-save-judge, services-form, names-from-keys; refusal-by-key after the services change; catalogue-lint last.
Card: house step 2 with shared-blocks and control-rule; helpers, locale and colour-pairs; plan-in-force; then the house's other steps.

## Two owners met on the way
| Fact or text | Copies |
|---|---|
| Plan too old: 3 intervals, at least 90 min | coordinator.py 674-675; card 14139-14140, with its own guess of the interval |
| Comfort weight's range | config_flow.py 1864; comfort_learning.py 44-45 |
| Day comfort 16 to 26 | const.py 1501-1502; card 16439 and 18163 (compared by a test) |
| Peak price 45 | const.py 519; topology.py 1380; sensor.py 2974 |
| Units of power and temperature | inputs.py 404-451; name_match.py 127 |
| Refusal sentences | services.py, for example 767 and 795; strings.json exceptions |
| No hot-water plan | sensor.py 1320 "no schedule"; 1565 "no heating planned"; 1319 "0 heating periods" (English states in all languages) |
| Silent window at full power | config_flow.py 2435 refuses it on the pre-fill save; the options page's check (3845) does not |
| Grey of secondary text | `CARD_TOKENS` 9182; raw at card 13171, 13229, 13259 and more |
| Notice box | card 10634; 16365 |
| Who releases a notice | issues.py `release`; coordinator.py 2831; __init__.py 450 |

## Refactorings worth doing without a finding
1. **Split the card.** 24,129 lines, 1,250 kB; the words of six languages are lines 49 to 6182, 434 kB, 35 % of it, and the house adds about 120 kB. Sound cut: words; values and formatting; tokens and shared style; plan source; chart; setup drawing and editor; process view; pages (advisor, savings, health); dialog with what-if and lanes; the cards themselves. First only the words: no logic, a third of the file, and translators stop meeting the code.
   Cost: tests/card.mjs 232 and card_rig.mjs 126 run the file as one script and take functions by name, so native imports break them. Cheapest: sources in parts, joined by a small script into the one shipped file, with a check that it is current. Users, frontend.py, cache and YAML dashboards then see no change. Price: a generated file in every card pull request, and conflicts with every open card branch. Size L for the words and the join, XL for all. Words before house step 1, the rest after the house; never beside it.
   Deleted: nothing at first; afterwards the raw colours, toFixed in text and typed limits, since a part's imports show them.
2. **One settings table as data.** Range, unit, default, page, who switches it off and which companion it needs, in a pure module; config_flow.py (4,054 lines) renders it. Deleted: `option_range`'s walk, the learners' bounds, the pair functions at 2435-2500, the wizard's own checks.
3. **One gate for entities.** See entity-gate. Deleted: three gate mixins and the hand-written `available` properties.

## Not read
No test, harness or finder patch was run or opened; pB.patch and pD.patch are known by their titles and figures only. climate.py, binary_sensor.py, button.py, debugger.py, repairs.py, setup_page.py, zone_flow.py, the blueprint and the five translations were seen only where a search led, and topology.py and legionella*.py the same. No finding in this pack touches a blueprint. Card: only the named places and the class list. House: house.md in parts, its style file in part, no picture opened. The two evidence files of D15-s2-80 are not in the register, so its figures were not checked. No picture of any card change was made.
