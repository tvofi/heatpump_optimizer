# verify-D14-1, audit round 13

Measured in the D14-s1 worktree, 4 vCPU shared box. Own harnesses: v_copy.py (01, 71), v_dup.py (02), v_gh.py (03, 04, 74), v_post04.sh (04), v_p10.py (72), v_rollover.py (73, 75), v_dhw75.py (75), v_gh74_input.py and v_orphan74.py (74). GitHub was not read.

## D14-s1-01: verify, low

- value: 23
- metric_definition: Strings per shipped language holding the rarer spelling of a percent, a degree or a numeric range
- method: copy_and_names.py re-run plain, --null, --perturb; own v_copy.py with own regexes, placeholders counted as numbers
- reproduced: 23 (null 0, perturb 24; load1 1.63, thread_factor 1.000)
- independent_value: 23 (percent 5, degree 1, range 17); 28 when single typographic quotes are counted too
- attacks: Overlaps D14-s1-71 on one string (en 7°C). Null 0, perturb 24, as stated. Drop-one-pair: without ranges 6, without percent 18, without degree 22, so 17 of the 23 are ranges and the count is not an English artefact only. The finder counts only double typographic quotes, so it misses the single-quote outlier 71 reports (5 more strings in translations). Consequence: a household reads 5% beside 5 %; nothing is done wrong in the house.
- reachable: Yes: Home Assistant shows these catalogue strings in the options flow, service descriptions and repairs; no stub involved
- class: N-copy-style
- seam_rule_enumerates: Partly: every string of six languages for percent, degree, range; strings.json and single typographic quotes are left out

## D14-s1-02: weaken, low

- value: 5
- metric_definition: Names assigned an equal non-trivial literal in two or more production modules, that state one rule and that no test holds equal
- method: static_seams.py re-run plain and --perturb; own AST scan v_dup.py, plus a scan of tests/ for an equality pin
- reproduced: 9 (perturb 8; --null is not an arm of this harness and prints the plain count; load1 1.74, thread_factor 1.000)
- independent_value: 8 names by literal_eval, 9 with 10**9; 1 pinned equal by a test; 5 unpinned one-rule names
- attacks: The count of nine names stands (own scan 8: it skips the expression 10**9 of _TALLY_MAX). PRICE_SOURCE_ENTITY is no fault: tests/debug_collect.py:1259 already pins replay_doc equal to const, and line 1255 requires replay_doc to import the standard library alone, so the proposed import would turn that check red. KEEP_MONTHS is one rule after all: wear.py:32 says it matches the ledger horizon. MODE_NONE, _SLACK and _TALLY_MAX name different things and agree by chance. Leaves five: CHANNEL_DHW, CHANNEL_SPACE, SCENARIO_LINE_PREFIX, TIBBER_API_URL, KEEP_MONTHS. All copies are equal today, so no household effect; a developer meets it only on changing one.
- reachable: Yes, production modules; no behaviour differs while the copies agree
- class: N-duplicated-rule
- seam_rule_enumerates: Partly: every same-name pair, but it cannot tell one rule from a coincidence, nor see a pin, nor the same rule under two names

## D14-s1-03: weaken, low

- value: 7
- metric_definition: Merges of main into a branch with a check whose latest conclusion is success at parent 1 and failure at the merge
- method: gh_rows.py re-run plain and --perturb; own recount v_gh.py from the raw check rows of the committed slice, GitHub not read
- reproduced: 8, non-main 7, of 21 (perturb 0; --null is not an arm and prints 8; load1 1.63)
- independent_value: 7 reddened, 8 greened in reverse, of 21
- attacks: The eighth merge, 68fbb5b1fe, counts tests / nightly-status, which was skipped at parent 1: by the finding's own definition (ran and did not fail) it does not count, and it is the one also red on main. Null control the finder lacks: in the same 21 merges, 8 have a check going from failure to success, so reddening is no more frequent than greening and the count does not show merging as a net cause. 7 is stable when nightly-ha and validate-hacs are dropped. Leave-one-out 7 to 8 on the finder's count. 324 of 345 merges are unmeasured, as the finding says. Consequence: a developer re-runs or repairs a head; the gate stops it reaching main.
- reachable: Development process only, not Home Assistant; the input is a recorded slice
- class: N-postreview-merge-red
- seam_rule_enumerates: Yes for the window, as far as check runs exist (21 of 345); its command reads GitHub and was not run here

## D14-s1-04: verify, low

- value: 3
- metric_definition: Comments on one stub thread carrying the same verdict line at one head after three runs of app_comment.sh, with the thread reads made
- method: double_post.sh re-run plain and --perturb; own v_post04.sh whose stub keeps and would serve the thread; own pair count from the slice
- reproduced: 2 (perturb 1, single run 1; load1 1.63)
- independent_value: 3 comments after 3 runs, 0 thread reads; 6 pairs within 11 s in 20 pull requests
- attacks: Three runs give three comments and zero thread reads, so the script never looks. A verdict for another head is refused (rc 1), so the head check works. bus.sh keeps a local posted record, which stops a repeat on one machine only. In the slice 7 of 20 pull requests carry two verdicts at one head: six pairs 7 to 11 s apart, one 680 s apart (5033, rightly left out). The caller of the second post was not found, so it is not proven that these pairs came through this script. Consequence: a duplicate comment for a reader; no merge decision changes.
- reachable: Development tooling, not Home Assistant; reached by any second caller or machine
- class: No exact class; nearest N-approval-rebuy (its same-head arm)
- seam_rule_enumerates: No: it drives the one script and does not list other posters

## D14-s1-71: verify, low

- value: 8
- metric_definition: Strings in strings.json and the six translations that hold the rarer quote family or an unspaced degree
- method: detect_copy_style.py re-run plain, --null, --perturb; own v_copy.py
- reproduced: 8 (quotes 6, degree 2; null 0, perturb 4; load1 1.63, thread_factor 1.000)
- independent_value: 8 (quotes 6, degree 2)
- attacks: Own count agrees: one single-typographic-quote string in strings.json and in da, en, fi, nb, sv, and 7°C in strings.json and en. strings.json and en.json carry the same text, so the distinct texts are 6. D14-s1-01 holds the same en 7°C string; the quote outliers are only here, the percents and ranges only there. The fi ellipsis remark is not an outlier (2 against 0). The null and perturb arms use a synthetic two-file fixture, not the shipped files. Consequence: none beyond appearance.
- reachable: Yes: the combi-store repair dialog and a service description show them
- class: N-copy-style
- seam_rule_enumerates: Partly: quotes and degrees in all seven files; misses the 22 percent and range strings of D14-s1-01

## D14-s1-72: weaken, low

- value: 1
- metric_definition: simulate_step calls on the event-loop thread per _record_accuracy pass of a real coordinator, and the milliseconds they hold the loop
- method: detect_p10_coupling_loop.py re-run with its arms; own v_p10.py builds a real coordinator from an entry config on a real asyncio loop, 40 passes an arm
- reproduced: 1 (null 0, perturb 0; load1 1.74, thread_factor 1.000)
- independent_value: 1.00 call per pass; 0.88 ms median, 1.69 ms max (provisional timing, load1 0.52, thread_factor 1.000)
- attacks: What the house does wrong: nothing. The call is real and one per cycle with the freeze gates unpatched, so the finder's hand-made ports did not invent it. But it holds the loop for 0.88 ms median, 1.69 ms at most, once per optimization cycle; P10 is about work that starves the loop. asyncio's default slow-callback threshold is 100 ms, so a board ten times slower would still be near a tenth of it (that factor is an assumption, not measured). Nulls: separate tanks 0, no wood reading 0, a one-hour gap 0. Only joined tanks with the pump inlet on the joining pipe, a wood tank probe, a supply probe and a space-dominant cycle reach it. The sibling scan s1/loop_kernels.py gives 0 loop kernels over 8 what-if asks.
- reachable: Yes: a sync step awaited on the loop; the executor stub plays no part because nothing is handed to an executor
- class: P10
- seam_rule_enumerates: No: it drives this one path; the class's other seams are not listed by it

## D14-s1-73: weaken, low

- value: 6.0
- metric_definition: Loss in the month's billed peak (kW), and in the December capacity line booked in the ledger, after the clock reads an earlier month and then returns
- method: detect_period_rollover.py re-run with its arms; own v_rollover.py steps the clock back across midnight on 1 January with one sample a second, and repeats with the trackers patched
- reproduced: 6.000 kW lost (null 0.000, perturb 6.000; load1 1.74, thread_factor 1.000)
- independent_value: 6.5 kW lost from the December ledger line at a 30 s step back; threshold 6.00 to 1.00 kW mid-month; 0 with the fix; 0 zones with a backward local date
- attacks: What the house does wrong: after such an event the capacity line for December is booked at 0.5 kW, not 7.0, or mid-month the level the planner defends falls from 6.0 to 1.0 kW, so it shaves load it need not. The utility's real bill is unchanged. How often: only when the clock reads an earlier month than the tracker's. A backward step of S seconds does that only within S seconds after a month change (2 s taken 2 s after midnight: no loss; 30 s: 6.5 kW lost); the finder's mid-month November reading needs a clock two weeks wrong while the integration runs. No time zone of the IANA set has a local date that runs backward in 2025 to 2040, so daylight saving never causes it. Nothing in the code stops it: both call sites pass dt_util.now(). Ignoring an earlier month removes the loss. Same pattern as D14-s1-75 in another module. The dhw_draws remark is not a live fault, parse_windows splits first.
- reachable: Yes, but only by a clock correction or a wrong clock; real dt_util.now is the wall clock, as in the stub
- class: N-period-rollover is nearest, yet its recorded mechanism is another one (the last window missing from the period)
- seam_rule_enumerates: No: one tracker and one remark; it does not list the other month and day comparisons

## D14-s1-74: weaken, low

- value: 1
- metric_definition: Handoff topics the predicate calls stranded in the recorded slice; and whether the real predicate discriminates on made-up topics
- method: analyze_gh_inputs.py: plain run fails, its input file is not in the tree; fed from the committed slice by v_gh74_input.py; own v_orphan74.py drives the real collect_orphaned_handoff offline
- reproduced: Plain run: FileNotFoundError. From the slice 1 stranded of 53, 1 without a handoff ref (null 0, perturb 1, both fixtures)
- independent_value: 1 stranded row in the slice; real predicate offline 1 of 5, null 0, perturb 2. The refs themselves were not re-read: GitHub is closed to this seat
- attacks: The row is there: one stranded topic (56.73 h, repair opener) and one body without a handoff. The finder's null and perturb arms are fixtures that already carry the verdict and never call the predicate, so they prove nothing; driven for real it discriminates (1 of 5, 0 when landed, 2 when a body is added). The universe is 53 in the slice against the 49 stated, taken at another moment. It is one topic in a snapshot younger than three days, not a code fault: it may be work still in hand, and the slice cannot tell. bus.sh orphans already lists stranded topics, so a tool exists, though it is not a standing check. No household effect; a developer could lose track of one branch.
- reachable: Development process only, not Home Assistant
- class: N-orphaned-handoff
- seam_rule_enumerates: Yes through the collector, which walks every handoff ref; the named command alone does not run without its input file

## D14-s1-75: weaken, low

- value: 3
- metric_definition: Day trackers that count more days than the calendar held, and the day the curve first steps or the drift alarm rises, per midnight clock flap
- method: detect_r13_full2_items.py re-run with its arms; own v_rollover.py runs seven ordinary days with 0 to 3 midnight flaps; own v_dhw75.py does so for the hot-water counter
- reproduced: 3 (null 0, perturb 3; bias -0.2, bias_days 6, samples 4; load1 1.74, thread_factor 1.000)
- independent_value: 3 of 3 trackers inflate: 2 extra days per flap for the alarm streak and for the hot-water samples (5 to 7 over five weekdays), curve step two days early; curve and alarm 0 with the fix (the hot-water tracker was not patched)
- attacks: What the house does wrong: one flap makes the heat curve take its first 0.2 K step on day 2, not day 4, and raises the drift alarm on day 3, not day 5; by day 7 the curve bias is the same -0.40 K as without a flap. The curve step is limited to 0.5 K a week and a comfort miss resets it. The early alarm can bring an automatic rollback two days early, but only where the bias was already out of band each day. The hot-water blend weight goes from 0.263 to 0.333 after five days with one flap. How often: only a backward clock step within its own length after midnight; no IANA zone's local date runs backward in 2025 to 2040. The finder's alarm arm needs two whole-day flaps with samples hours apart. Each flap adds 2 days; patched trackers give the null result. Same pattern as D14-s1-73.
- reachable: Yes, but only by a clock correction at midnight or a wrong clock
- class: N-period-rollover is nearest, yet its recorded mechanism is another one
- seam_rule_enumerates: No: three fixed trackers and the ledger; heat_curve.py:528, wood_fuel.py:258, coordinator.py:7453 use the same kind of comparison and are not listed
