# Is "one source of truth" demanded clearly enough? (measured at main `1a7fac2950`)

Does a text or measure say that two places must not decide the same thing?

1. **Audit dimensions: partly.** Only D7 (architecture) tells a finder to look in the product for a rule written twice, and it gives no way to list them. D11 is clear, but covers policy files only.
2. **Architecture score: no.** It sees copied code. Joining three real pairs moved it by 0, 0 and -0.0014 (slightly worse); planting a word-for-word copy cost 4.07.
3. **Architect's contract: partly.** It calls a part of the code with two owners a finding. It does not mention a fact, number, ranking or text decided twice.
4. **Objective function: no, and it need not.** It counts bugs that reach users, so it notices a pair only after the two disagree in a release.

What this lets through today: an empty setup gets three different answers to "which sensor next" (outdoor sensor, buffer-tank sensor, pump power meter). The card's comfort slider stops at 24 °C while the settings accept 26 °C, so a home set to 25 opens at 24.

**Proposals, in order of value**
1. **D7 step 8:** name facts, limits, rankings and texts, not only "duplicated shapes", across Python, card, services and texts. Fits the cap.
2. **A test comparing the card with Python:** slider limits, fallback values and attribute names. It would have caught the slider and the unpublished zone data.
3. **One home for the rule:** `fixer.md` step 17, replacing "no concept duplicated". The architect's contract changes one sentence. Both fit the caps.
4. **Give the architect the table below** for this round. The finders need not be stopped.
5. **No new score metric.** Leave the objective function as it is.

**Decision needed:** whether to change those three sentences (exact text under "Proposed wording") and order the test.

---

## 1. What each text demands, and its reach

| text | sentence | reach |
|---|---|---|
| `dev/governance/dimensions/D7.md:31-34` | "Per rule written twice, enumerate implementations by a seam rule written as code, drive all with the same probes (an agreement test), report disagreements, name one owner." | Different computations of one rule are included. Titled "Duplicated shapes"; no list command; does not name defaults, bounds, texts or the card; asks for disagreements only |
| `D7.md:24-25` | each module needs "one owner" | modules |
| `D11.md:70-82` | "no duplication, that creats risks of divergence" | policy files only |
| `D6.md:24-27` | "One executed check per claim against deciding code" | a text that is false today. An equal second copy is a true claim, so it is no finding |
| `D5.md:24`, `criteria/D5-criteria.md:38` | "S3 one home per fact" | repeated paragraphs in `README.md` and `docs/*.md` |
| `D2.md:23-24` | scalar against batch simulation step parity | one named pair |
| `D8.md:25-40` | an operating state is checked against the plan's own draw | operating states |
| `D14.md:17-22` | re-run every class in `bugclasses.json` | class P2 "One fact decided twice by divergent predicates" is real, but its lister reads Python only (section 3) |
| `D4.md:23-28`, `criteria/D4-criteria.md` | field defaults and selector ranges of the config flow | config flow; no sentence compares the card with Python |
| D0, D1, D3, D9, D10, D12, D13, D15, D16, D17 | nothing on one source | - |
| `COMMON.md` | nothing on one source | - |
| `architect-planner.md:21-22` | "the owning seams (one owner per concern) ... A seam with two owners is itself a finding." | code seams |
| `architect-planner.md:25` | "merge (same root at one seam)" | merges findings, not sources |
| `plan-review.md`, `judge.md`, `verifier.md` | nothing on one source (the judge's "Dedup" is about findings) | - |
| `designer.md:14-16` | "Name the owning seam ... by `fixer.md` step 17's rules" | points to the fixer's rule |
| `fixer.md:217`, `:231`, `:233` | "one owner per concern"; "the existing mechanism, never a parallel one"; "no concept duplicated" | widest wording; binds added lines only (`:216` "judged on added lines") |
| `fix-review.md:114-115` | a breach is `architecture-unsound` | enforces the row above on a diff |
| decision 0018, `objective.json` | 13 terms, none on duplication | an escaped bug counts under `escapes` |
| decision 0015 | target dS >= +22.7 | inherits the score's reach |

**Score metrics.** `vector.py` holds 16 scored metrics. Four concern copies: `duplication_copies` (normalised statement windows of 30+ nodes), `literal_clone_copies` (equal expressions of 6+ nodes), `card_clone_copies` (20-token windows), and gate-only `shape_copies`. All compare spelling. `ABOUT.md:383-385` says so: "9 are spelled differently, which is what a census on spellings cannot see."

## 2. Score measured on scratch copies

Command: `python3 tools/audit/archscore/vector.py ROOT > v.json`, then `score.py --delta base.json v.json`.

| change | dS | verdict | what moved |
|---|---|---|---|
| null control: untouched copy | 0 | NULL | nothing |
| null control: one local variable renamed | 0 | NULL | nothing |
| nine defaults typed again in `optimizer.py` now read from `const.py` (`join-defaults.diff`) | 0 | NULL | nothing |
| finite-number checks in `entity.py` and `sensor.py` call `const.finite_float` (`join-finite.diff`) | 0 | NULL | nothing |
| one ordering function for the three sensor lists (`join-next-sensor.diff`) | -0.0014 | WORSENS, inadmissible | `coord_footprint` 2068 to 2070 |
| positive control: `rank_sensor_gaps` pasted in again under another name | -4.0667 | WORSENS | `duplication_copies` 3 to 4 (-2.87), `dead_members`, `params_over_10` |

The joins are measuring sketches: no test suite was run on them. The sensor sketch orders all rows in one place but does not merge a sensor named twice. The cause of its two extra footprint statements was inferred, not isolated.

**Effect on the plan.** `architect-planner.md:38-42` sizes the round by dS and allows refactor groups with no finding "chosen for architectural value". A join is therefore allowed but adds nothing to the target.

## 3. Traced cases

"Finder" means one whose brief points there. "Stopped" means a check that would refuse a third copy.

| case | holds at main? | finder and evidence | score if repaired | architect must join? | third one stopped? |
|---|---|---|---|---|---|
| A. next sensor to add | yes; run, below | D7 step 8 if the finder thinks of it; evidence is one probe giving different answers. P2's F17 reads `rank_sensor_gaps` alone | -0.0014 | only if reported as a finding | no; `tests/features_surface.py:6529-6563` compares labels, not order |
| B. `zones`, `zone_forecast` | yes, as a reader with no writer | none reliably: D4 draws from fixtures that supply both keys (`tests/card.mjs:19787-19791`) | not measured; no metric counts it | no | no |
| C. day-comfort limit: card 24, settings 26 | yes, disagree | none told to; D4 scores hit size and labels, not limits | not measured; no metric compares card and Python values | no | no |
| D. wood price minimum: service form 1, schema and options 0 | yes, disagree | D7 step 8 at best | not measured | no | no; the comparing test exempts this field (`features_surface.py:6147`) |
| E. nine optimizer defaults typed twice | yes, agree | none: D6 finds nothing false, D7 asks for disagreements | 0 | no | no |
| F. "a planned step is running" above 0.05 kW: card and Python | yes, agree | D7 step 8 at best | not measured | no | no |
| G. numbers typed in setup texts | yes, agree in the sample | D6 only once one is false | not counted | no | partly: `tests/doc_claims.py` pins some |
| H. service form limits against options | typed twice, compared on every run | not needed | - | - | **yes**: `features_surface.py:6140-6195`. This is the pattern to copy |

**Case A, run with `next_sensor.py`** (sample prices and loads; first answer of each):

| setup | `rank_sensor_gaps` (`topology.py:1375`, money) | `rank_sensor_advisor` (`topology.py:1627`, model spread) | `feedback_gaps` (`thermal_model.py:1630`, fixed order) |
|---|---|---|---|
| nothing configured | outdoor temperature, 151 SEK/month | buffer tank; outdoor is last and unpriced | pump power meter |
| pump power meter only | outdoor temperature | buffer tank | nothing |
| house meter, outdoor and hot water configured | nothing | buffer tank | pump power meter |

They measure different things, and `topology.py` calls the second "the inverse of `rank_sensor_gaps`". The fault is that a user sees several "add this next" lists with no single order. The fourth source holds in a weaker form: `strings.json` recommends the hot-water sensor, the compressor-frequency sensor and the flow meter by fixed wording. No sentence was found that contradicts a ranking outright.

**Case B.** The card reads them at `www/heatpump-optimizer-card.js:6222` and `:6250`. No Python file publishes either. `docs/architecture.md:518` records it: "no zone rows are published yet, so the card reads the setup layout alone". So this is an unfinished feature that is written down, not two deciders. Room traces are not drawn.

**Case C.** Slider `min="16" max="24"` at card `:18138`; `const.py:1501-1502` gives 16 and 26; `services.yaml` gives 26. Chromium, given the same slider markup with 25 or 26, holds 24 (`slider.txt`). The number beside it is written from the stored value (`:18142`), so the two differ on screen until it is touched. The full card was not opened.

**P2's lister, run today:** 115 sites, 42 seams, 32 live (record: 33). It parses only `*.py` of the integration, in 18 hand-written families taken from past findings. It lists none of A (as a pair), B, C, D, E, F or G. The class that fits agreeing copies, `N-duplicated-rule`, is open with no detector.

## 4. Is the rule itself single?

No. It is stated in at least nine places with four reaches:

| place | reach |
|---|---|
| `fixer.md:217,231,233` | any concept, added lines |
| `architect-planner.md:21-22`, `design-review.md:9` | code seams |
| `D7.md:31` | rules in the product |
| `D11.md:70-82`, quoting `RULINGS.md:20-22` | policy texts |
| decision 0003 `:69-70` | lists: import, or byte-compare |
| `tests/README.md:215-233` | tests must call production, not copy it |
| `bugclasses.json` P2, I4, N-duplicated-rule | disagreeing guards; parsers; agreeing copies |

They do not contradict each other. The gap between them is a product fact held in two kinds of file while the copies still agree.

Two examples inside the governance files:
- Decision 0015 and the architect's target speak of 17 scored metrics; `vector.py` has 16.
- `duplication_copies` is one name for two counts: budget 0 in `tests/structure_budgets.json`, 3 in the score, which also counts copies with lines between them.

## 5. Proposed wording (`proposed-wording.diff`)

**Home, `fixer.md` step 17**, replacing "no concept duplicated":
> one place decides each fact, rule, default, ranking or text; the rest read it, or a named check compares them on every run;

**`architect-planner.md:22`**, replacing "A seam with two owners is itself a finding.":
> A seam or a fact with two owners is a finding.

**`D7.md` step 8**, replacing the step:
> **One fact, two deciders** (`fixer.md` step 17), different code included: rules, defaults, bounds, rankings, texts; Python, card, services, strings. List them by a command and, per question the product answers for a user, every place that answers it. Drive all with the same probes; report each disagreement, and each agreeing pair no check compares; name one owner. `shape_copies` is a floor below the clone window, never the census.

`designer.md` and `fix-review.md` already point to step 17 and need no change. D11, decision 0003 and `tests/README.md` keep their narrower rules.

| proposal | cost | would have caught | strongest reason against |
|---|---|---|---|
| D7 step 8 | +45 tokens (556 of 607); the lister runs in 6 s; reading 169 rows | A, C, D, E, F, G | most rows agree and harm nobody today, so it can bury D7 in small findings. One finding per family limits that |
| card-to-Python test | one test beside `features_surface.py:6140`; seconds per run by its neighbours' shape, not measured | C; B if unpublished names must be declared; the card half of F | card fallbacks are typed in several styles, so the reader must be kept in step with the card |
| rule in `fixer.md` 17 | +28 tokens (5193 of 5216) | a new copy at review | "a fact" is broad; a reviewer could block harmless literals. The "or a named check" half is the way out |
| architect sentence | +0 to 1 token, within its cap of 1325 (`--budgets`) | makes A a planned join | the architect already may do this |
| score metric | - | - | **not proposed**: literals can be moved, renamed or wrapped to satisfy it, and different code cannot be counted |

## 6. Listing the candidates

`python3 twice.py REPO` (6 s) prints **169**: 6 card fallbacks, 2 card attributes no entity module names, 49 service form limits, 94 numbers in setup texts, 18 defaults typed again in Python.

Random 20 (`--sample 20 12`, `sample20.tsv`): **13 real and compared by nothing** (12 agree today; the other is `zones`), **5 typed twice but compared by a test**, **2 not a pair**.

**It is not complete.**
- It missed C, D and F, which were found by reading: it lists literals, it does not match a slider to its option.
- Two different computations answering one question cannot be listed by a command here. Pairing functions by shared name words (`--names`) adds 746 rows; it contains the two sensor rankers but not `feedback_gaps`. Of 18 such rows drawn, none was an evident pair by name; they were not opened. This half needs the list of questions the user is told an answer to, which is why step 8 names it.

## 7. The round's finders already started

Without the change they would probably miss B, C, E, F and the agreeing part of G. A and D depend on one D7 finder thinking of them. The architect can repair this from the table: step 6 allows groups with no finding if they carry evidence, and this file supplies it. The table is not a census, so the rest waits for the next round's D7.

## 8. Pairs for the architect

| what is decided | where | disagree today? |
|---|---|---|
| next sensor to add | `topology.py:1375`, `topology.py:1627`, `thermal_model.py:1630`, texts in `strings.json` | **yes**: three first answers for an empty setup |
| highest day comfort temperature | card `:18138` and `:16414` (24); `const.py:1502`, `services.yaml` (26) | **yes** |
| lowest wood price | `services.yaml:435-441` (1); `services.py:180`, `config_flow.py:558-566` (0; 0 means unpriced, `wood_fuel.py:186-196`) | **yes** |
| step of the quiet-mode slider | card `:18425` (0.01); `config_flow.py:1921`, `services.yaml` (0.05) | **yes**, small |
| zone names and room traces | card `:6222`, `:6250`; no publisher | reader without a writer, documented |
| nine comfort, hour and weight defaults | `optimizer.py:2646-2674`; `const.py:1491-1506`, `:1839` | no |
| day hours, day comfort, lowest hot water when an attribute is missing | card `:18196`, `:18197`, `:18324`, `:6995`; `const.py:1505`, `:1506`, `:1495`, `:1555` | no |
| lowest hot-water setting (35) | card `:6994`; `config_flow.py:1769`; `services.yaml` | no |
| planned step counts as running (0.05 kW) | card `:8183`; `thermal_model.py:1314` | no |
| boost length (8 h) | card `:14210`; `const.py:1223`; `services.yaml:54-63` | no |
| manual-plan window (20 h) | card `:6979`; `const.py:1836` | no |
| operating modes, boost channels | `services.yaml:27-40`, `:65-77`; `const.py:1865`, `boost.py:138`, `manual_plan.py:50` | no |
| room limit 32 | `strings.json:1796`, `:2397`; `rooms.py:41` | no |
| solar gain range 0.3 to 2.0 | `strings.json:2047`; `const.py:1315-1316` | no |
| open-window relief 1 °C, floor 15 °C | `strings.json:2281` (its twin at `:2029` is compared); `const.py:1469`, `:1858` | no |
| retry every 5 minutes | `strings.json:1828`; `pump_arbiter.py:271` | no |

Not a pair: `thermal_model.py:507` cooling rate 0.0 against the constant 6.0. Zero there means "derive from the tank size" (comment at `:500-506`).

## 9. Not read, not run, and limits

- Most files were read by helper seats that returned quotes with line numbers, because a routing hook limits direct reading in this box. The scores, the sensor run, the slider run, P2's lister and the policy budgets were run directly or by script. Line numbers may be off by a few.
- `RULINGS.md`, `bugclasses.json`, `tests/structure.py`, `tests/entities.py` and `metrics/common.py` were searched, not read whole. Decisions other than 0015 and 0018 were searched only. `DX0.md` was not opened; one search printed two of its lines, which were not used.
- The 20-row classification is one reader's static reading.
- Section 1's "nothing" means no sentence was found by that reading.
- No test suite or gate was run. Nothing on main was changed; no pull request or issue was opened.
