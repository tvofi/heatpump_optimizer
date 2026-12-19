STATUS: FINAL

D5 slice 2 of 3 (seats D5-s2, D5-s5, D5-s8 = scopes.json D5 seats at 0-based index 1,4,7). Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Updated 2026-12-19T15:40Z.

## Universe (enumerating commands, run at the baseline root)

- M4 comment units: `python3 tools/audit/text_ledger.py units --dim D5 --seat D5-<s> --repo . --ref HEAD` -> s2 2315, s5 4551, s8 5008 (universe=11874; 10 of s2 are README/docs `file` units)
- M1/M2 (s2): `python3 tools/audit/text_ledger.py outline --seat D5-s2 --repo . --ref HEAD` -> universe=466 rows (s2 harness files print none)
- M3 (s2 docs): `python3 tools/audit/text_ledger.py units --dim D6 --root . README.md docs/{CONTRIBUTING,architecture,automations,configuration,dashboard-card,ecl110,heat-curve,how-it-works,setup}.md` -> universe=3918

## Coverage by sub-seat ledger (rows written / chunk size)

- c1 (chunk1.tsv, M4): examined=1325 of 1325
- c2 (chunk2.tsv, M4): examined=2064 of 2064
- c3 (chunk3.tsv, M4): examined=737 of 737
- c4 (chunk4.tsv, M4): examined=1239 of 1239
- c5 (chunk5.tsv, M4): examined=1303 of 1303
- c6 (chunk6.tsv, M4): examined=1249 of 1249
- c7 (chunk7.tsv, M4): examined=1987 of 1987
- c8 (chunk8.tsv, M4): examined=649 of 649
- c9 (chunk9.tsv, M4): examined=1311 of 1311
- d1-m2 (M2 outline): examined=466 of 466
- d1-m3 (M3 part A): examined=1506 of 1496
- d2-m3 (M3 part B): examined=2422 of 2422

## Findings: 45

- D5-k2-1 [low/C2] Seven harness comment units name a path, workflow job, production symbol or file:line that does not resolve at baseline, in present tense: tools/audit/prepr.sh and governance.yml's pr-contract job, tools/audit/README.md, dev/programme/carri
- D5-k2-2 [low/C2] Comment units name files that no tracked path resolves. Two cases are clear failures. (1) dev/audit/harnesses/thermal_parity.py:24 cites tools/audit/README.md for the harness contract, but that file moved to dev/audit/README.md (tests/layou
- D5-k2-3 [low/C1] Two comments in tests/card_drift.mjs state facts the card and its history contradict: the resetSide comment says the shared-step pattern ids 'count up per render, process-wide' (the shipped card has no _sharedPatternSeq; ids are per card an
- D5-k2-4 [low/C1] Two comments in tests/card_browser.mjs disagree with the lane's own code: p9Grid's comment says '7 cells per state' while p9Grid builds 9 (3 viewports x 2 languages + 3 pushes, two of them the theme-vs-OS mismatch cells added below it), and
- D5-k2-5 [low/C1] Comments that enumerate a shared test library's importers omit one: tests/card_rig.mjs's header and tests/closure.py's NOT_A_TEST note name three Node importers of card_rig.mjs while tests/card_browser.mjs is a fourth, and tests/closure.py'
- D5-k2-6 [low/C1] tests/closure.py comments state tree facts the baseline contradicts: the module docstring's measured reach ('the card's JavaScript reaches six', 'the optimizer reaches fourteen of sixteen') against tests/closures.json's 8 and 37 of 43; thre
- D5-k2-7 [low/C2] tests/closure.py comments name repository paths that do not exist: tools/audit/w5-partition/coverage_tree.sh (twice; the script is tools/coverage/coverage_tree.sh) and dev/audit/rounds/round4/D11/governance_cost.py (entities.py loads tools/
- D5-k2-8 [low/C4] Two tests/closure.py comment units recount INERT entries that are no longer on the list and carry no constraint on the entries around them: the tests/README.md note (was here until #938) and the 38-line note at the end of INERT ('The workfl
- D5-k2-9 [low/C2] Comment units in four chunk-4 test files name 13 references that do not resolve at the baseline: a deleted path tools/audit/round2/D10/B/harness.py with commit 757e164 (not in the object DB) twice, commit bb5336e8, and a `_entity` helper co
- D5-k2-10 [low/C1] Six statements in tests/config_flow_steps.py comments are contradicted by the code they cite: 'fifteen' options steps/pages at L46, L252, L617 while options_steps (the tuple under L617) holds 25 and the run prints options_steps_covered=25/2
- D5-k2-11 [low/C1] tests/doc_claims.py's module docstring says the check 'derives BOTH sides for seven claim shapes' and then lists nine shape bullets; check_comment_length's docstring says 'no test comment gains a sentence over 40 words' while the comment ra
- D5-k2-12 [low/C1] tests/coverage_ratchet.py's module docstring opens 'Three numbers, all recorded in tests/coverage_budgets.json', but the file holds five numeric rows (package floor, ceiling, pragmas, config_flow_percent_floor, module_percent_floor), which 
- D5-k2-13 [low/C1] tests/cycle_lane.py's comment on RETAIN_FLOOR_B says 'The floor is 2x the larger of those' (clean readings up to 8406 B/cycle), but RETAIN_FLOOR_B = 16384, 1.95x 8406 (2x would be 16812).
- D5-k2-14 [low/C1] The admin-services comment says the gated set read off the registry is eight, but services.py registers ten actions through async_register_admin_service (the eight write actions plus two assistant actions), and the test's own _ad_admin tabl
- D5-k2-15 [low/C2] The five I1-pin comments in finite_boundary.py cite production lines (coordinator.py:1371, flow_lift.py:210, price_model.py:368, dhw_draws.py:136, ledger.py:117) that no longer hold the cited code; the guards now sit at coordinator.py:2989,
- D5-k2-16 [low/C1] finite_boundary.py's module docstring says the test 'has two arms', yet the file is sectioned into Arms 1-6 plus the I1 pins, and two different sections are both headed 'Arm 5' (the instant bound and the store version seam); the docstring n
- D5-k2-17 [low/C2] Three comment references resolve to nothing in the tree: features_plan.py names '(_hot_water_score)', a symbol no code defines (folded into _hot_water_better at 84f3fe4513); features_plan.py's '(no :492 build)' is a bare line number naming 
- D5-k2-18 [low/C1] The battery comment in features_plan.py says a DHW tank or buffer store loses 'to a fixed 20 °C', but battery.py gives each tank store its configured room (params.buffer_room_temp, params.tank_room_temp, store.ambient_c; 20 °C only as the u
- D5-k2-19 [low/C1] features_plan.py's module docstring presents 'The spans here:' as the script's list, but it names 5 of the 24 R.section spans the file runs; 19 (inputs freshness, solver-coopt, hybrid P2/P3C/P4, solar forecast, D0 breach price, nightly cold
- D5-k2-20 [low/C4] The slab-replay comment in features_model.py is two-thirds history (the slab 'opened' at the stand-in, 'settled about 1 K cold', the scale 'booked it (0.90 after 4 days)'); the one sentence stating the code's behaviour is the last, and dele
- D5-k2-21 [low/C1] 12b_combined_without_06.py's docstring lists attempt 06 (passthrough properties) among the games it chains, but its run tuple omits 06 -- the docstring is a verbatim copy of 12_combined_evasions.py's and contradicts the file's own name and 
- D5-k2-22 [low/C1] score.py's module docstring states the weight rule as w = log2(1 + defect cost in hours) of the metric's register class; score.weights() divides the class cost equally among the class's metrics first, so the two N-shared-config metrics weig
- D5-k2-23 [low/C1] bus.sh's header (THE ORDERING) and a self-test comment say `dispatch` refuses a head that carries no dev/programme/delivery/<pr>.md; dispatch() reads no delivery row (retired, card C5, as bus.sh:812-813 and :1485 say).
- D5-k2-24 [low/C1] governance_cost.py's METRIC docstring defines governance jobs as 'every job in .github/workflows/governance.yml -- policy-docs, env-matrix, wave-script, pr-contract, record'; governance.yml defines instrument-self-tests and no pr-contract (
- D5-k2-25 [low/C2] Four docstrings name files no tracked path carries and their own code does not create: new_metrics.md (where common.py says the role engine's blind spots are listed), RCA-BULK-4's name_sort_families.py and family_check.py, search_relabel.py
- D5-k2-26 [low/C1] `# never-empty:` justification comments state counts the code contradicts: seven cloud-setup.sh comments say `vars is the seven-line output of variables, asserted above`, but variables() prints eight lines and no line count is asserted; two
- D5-k2-27 [low/C1] Two merge_train.py comments on module constants are false of the code: (a) above POLL_SECONDS, `One check-runs read per head every five minutes ...; 24 reads wait two hours`, while wait_ci (the check-runs poller, default polls=24) sleeps mi
- D5-k2-28 [low/C1] tools/audit/seat/orchestrator_tick.py carries comments its code contradicts. (a) The module docstring's usage gives --only as TRAIN,PRS,WORKERS,PLAN,MAIN, but Tick.run also takes ETA, STATE, REPLAN and CARRY. (b) The WORKERS section says ST
- D5-k2-29 [low/C1] tools/audit/seat/open_driver.py's module docstring gives the skip reasons as moved, no-body, landed, fix-branch, seen, live, backoff, stuck, stale-checkout and cap. run_pass also logs 'SKIP <topic> <sha8> batched' for every triage-/roster- 
- D5-k2-30 [low/C2] Comment units in the chunk's tools/audit/seat files name files that do not exist. The open_pr.sh header calls the script openpr.sh, but the file and its own usage line are open_pr.sh. owner_only.py:466 cites ev/repro_probe_r2.txt, which is 
- D5-k2-31 [low/C1] Two comments in tools/pr/ci_predict.py are contradicted by the code they describe: the JOB comment says gate.REQUIRED pins every JOB value but `ledger`, while `ledger` is no JOB key and the one unpinned value is `instrument`'s (governance /
- D5-k2-32 [low/C1] Two count words in tools/pr/prepr.sh comments are contradicted by the programs the steps run: step 3c says 'the five copies of the shared prompt block', while tools/policy/fragments_sync.mjs checks 4 web-*.js scripts; step 6d' says '`mutant
- D5-k2-33 [low/C1] tools/release/stamp.py describes the record-class predicate with a smaller set than the code holds: the RECORD_CLASS_RES comment says the node copy 'carries the same three regexes' while the tuple (and its copy) holds six, and the module do
- D5-k2-34 [low/C2] Comment units in tools/pr/ and tools/release/stamp.py cite as current a path, document or numbered item the tree does not hold: tools/audit/prepr.sh as shared_root's home (gh_comment.py) and as the self-test command (prepr.sh header), tools
- D5-k2-35 [medium/S1] Three doc sentences state that the published saving does not subtract firewood's cost, but the code subtracts an estimated firewood cost from both the monthly and the 24 h saving whenever the firewood price is known. automations.md:147,182,
- D5-k2-36 [low/S1] docs/setup.md counts the finish-setup menu as three answers in its TOC, heading and the 'Adding the integration' paragraph, and its menu picture shows three buttons. The same section's body (setup.md:165) and README.md:518 say four, or five
- D5-k2-37 [low/S3] docs/configuration.md states the comfort-schedule settings twice. Under 'Comfort and temperatures' it says the seven weekday fields 'are those of the Temperature settings screen, with the same defaults, ranges and cross-checks', then repeat
- D5-k2-38 [low/S2] docs/ecl110.md is an orphaned document. Neither README.md nor any docs/*.md links to it, and no product code names it. It is a 7-line 'Moved' stub whose content lives in docs/heat-curve.md, yet it is still enumerated as a document in the D5
- D5-k2-39 [low/C1] docs/how-it-works.md 'Heat loss, wind and rain' gives one formula, U_base x house_heat_loss_scale x (1 + wind_sensitivity x wind) x rain multiplier, for every step; on a two-zone house ThermalModel._zone_loss gives the lower floor half the 
- D5-k2-40 [low/C1] docs/how-it-works.md 'Several starting points, not one' says each space solve scores five candidate profiles including 'a flat half-headroom guess'; the code's start sets are five only on a one-zone house: a two-zone house gets six (_space_
- D5-k2-41 [low/C1] docs/heat-curve.md 'Options' says 'All eleven settings live on the options page Heat curve control ... the eight below, and the three of the offset entity'; the page's field registry holds fourteen: the three kind-persistent settings (band,
- D5-k2-42 [low/C1] docs/architecture.md 'Why the version floor is where it is' explains the 2025.6.0 floor by 'seven of those eight actions would lose the response'; services.py registers ten admin-only actions, nine of which pass supports_response (export_tu
- D5-k2-43 [low/C2] docs/how-it-works.md says 'where a figure came from a measurement, it says so', but five measured figures state no reproducible basis: 2.6-4.7 kWh displaced 'in the validation scenarios', 28.55 vs 23.28 SEK 'on the winter scenario', 'about 
- D5-k2-44 [low/C5] 229 prose sentences over 40 words across the four docs (configuration.md 119, how-it-works.md 76, heat-curve.md 24, architecture.md 10; table rows and code fences excluded), split by text_ledger.py's own sentence rule. Enumerating rule: eve
- D5-k2-45 [low/C5] Property: no comment or docstring sentence in the slice's code cells runs over 40 words (D5-criteria C5). Rule enumerating the seams: each sub-harness below over its chunk of `text_ledger.py units --dim D5 --seat D5-s2|s5|s8`. It fails in e

## Sub-seat summaries (non-findings, gaps)

### c1.summary.md

# c1 summary (D5, step M4, chunk1.tsv: comment units of 257 dev/audit/harnesses files)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.

- Units in chunk: 1325 (744 comment, 581 docstring). Rows written: 1325 (ledgers/c1.tsv).
- `text_ledger.py check --dim D5` over the 257 files with this ledger: units=1325 rows=1325 claims=1151
  false=1 stale=6 true=1092 unverifiable=52 unrowed=0 orphan=0 malformed=0. no-claim: 174 (pragma-only
  units like `noqa`/`type: ignore`/`shellcheck`, and short section labels).
- Findings: 2 (findings/c1.jsonl), both perturbation-checked (both readings quoted in the file).
  1. C5: 299 prose sentences over 40 words in 186 units across 159 files (harness c5_long_sentences.sh).
  2. C2: 8 unresolved names in 7 units (harness c2_unresolved.sh): tools/audit/prepr.sh plus governance.yml's
     pr-contract job (pr_contract_shapes.py), tools/audit/README.md (k1725), carry-2065.json (cop_duty_floor),
     merge_train.blind_classify_readers (classify_busy_domain), prelude.pins_due (c7_replay),
     prelude.wait_earlier (r10_codescan_wait_race), coordinator.py:878 (r10_cop_gate_vent).

## How rows were judged
- C2 for every unit, by script: every repo-root path (git ls-files), every backticked identifier and every
  `module.attr` whose module is a tracked .py file (def/assignment grep), every `file.py:N` line reference.
- C1 by script for numerals: each numeral in a unit was looked for in its file's code. Where it was missing
  and the unit records a measurement (run ids, "Measured", RESULT values), the row says `unverifiable`
  (needs the harness re-run on its recorded inputs or the GitHub API).
- Read against the code by hand: 30 units (rows whose command is a specific sed/grep, e.g. the retry
  schedules in livehead_cancels.py and r10_gate_busy_defer_3.py, MAX_PAGES arithmetic in
  r10_codescan_wait_race.py, the dip geometry in r10_dhw_charge_settle_p90.py, the indent claim in
  r10_pusher_reap_launch_mutants.sh, the combination claim in r10_channel_running_rule.py). The 80 copies
  of `repo_root`'s docstring were checked at all 125 tracked sites.
- C5 by script (c5_long_sentences.py). C4 was screened with a history-marker heuristic (32 units over half
  history); on reading, those units name which probe/round a row reproduces alongside the shape it builds,
  so deleting the history would lose the row's identity. No C4 finding. C3: no unit found whose every fact is
  readable from its statement's identifiers and literals, beyond one-line labels already rowed no-claim.

## Non-findings (checked and held)
- `The directory holding custom_components/heatpump_optimizer/manifest.json.`: true at all 125 sites.
- All backticked identifiers resolve somewhere in the tree. The two that appear only in comments
  (`_SaCoord`, `heat_per_kwh`) are illustrations, not references.
- h9_basin_coverage.py, r10_partload_residue.py and r10_fahrenheit_setpoints.py name removed symbols
  (`stress.SCENARIO_BASIN_MIN_COVERED`, `wood_fuel._plan_partload`, `setpoint_check._read_setpoint`), but they
  present them as an earlier tree's shape, so they are not counted.
- r10_rca_sweep_settle_loop.py:53 `SWEEP_DELAY_S = 12` beside "(#3282 replay: +11 s)": the comment cites the
  replay figure and the constant rounds up. Not counted.

## Gaps
- For 1022 descriptive units the `true` verdict rests on the scripted checks above (names, paths, line
  references, literals), not on running each harness. Long behavioural docstrings were spot-read
  (features_freeze.py's module docstring was checked against tests/entities.py and budget_raise_gate.py), not
  read in full.
- 52 `unverifiable` rows record measured figures or GitHub API behaviour, which cannot be re-run offline.

## For other dimensions (code, not comments; not D5 findings)
- pr_contract_shapes.py:86 raises KeyError at baseline: there is no pr-contract job in governance.yml.
- r10_cop_gate_vent.py:423 calls `_fold_flow_lift(c, now)`, but the baseline signature takes
  (coord, now, split), so that arm raises TypeError at baseline.


### c2.summary.md

# D5 finder sub-seat c2: chunk2 (step M4, comment units)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Universe: chunk2.tsv, 2064 units in 197 whole files
(tests/card.mjs 805, dev/audit/harnesses/* ~1000, tests/*.py 279, docs/img/* 76).

## Counts
- Units in chunk: 2064. Ledger rows written: 2064 (`text_ledger.check`: unrowed 0, orphan 0, malformed 0).
- Claims: 1004. No-claim: 1060. The no-claim rows hold no identifier, path or number: prose, section rules, `noqa`/`type: ignore`
  lines, and 3 card.mjs regex fragments that the scanner reads as comments.
- Verdicts: true 984, stale 1, unverifiable 19, false 0.
- Findings: 2 (C5, C2), both hygiene/low, each with a harness whose number moved under its perturbation. Both readings are in the jsonl.

## Method
1. Rebuilt each unit's full text through `text_ledger.units_of` (the chunk TSV truncates text at 200 characters).
2. C2 check on every unit, done mechanically: backticked names and snake/camel/UPPER identifiers had to appear in some tracked
   file other than the unit itself; paths were checked against `git ls-files` (exact path or suffix). Each of the 54 misses
   was read by hand. They are placeholders, math symbols, RESULT-name families, out-of-tree evidence cited by branch, or the
   real failures.
3. C5: measured with the tree's own instrument, `tests/comment_ratchet.long_units`.
4. C1: compared numbers against the code within -15/+60 lines (178 candidates), read RESULT names in docstrings against the
   print calls, compared "default N" claims against argparse/argv code, and compared card constants against card.js. About 60
   units got a hand-executed check (listed in the ledger's command column). All held except thermal_parity.py's stale path.
5. C3 (short comments whose words are a subset of the next statement's tokens) and C4 (history-marker sentences over half of
   a unit): 14 and 5 candidates. Reading them found no unit whose deletion loses nothing, or whose history displaces a reason.

## Non-findings (checked and held)
- block_duty.py: 30-65 / 30-80 degC grids, the 70 degC cap (`dhw_hard_max_temp` min(70, ...)), the 60 min hold-off
  (`boost.HOLD_OFF_MIN`), 2 L combi, and the 1 K/3 K tank model.
- assistant.py: 50 keys across 10 pages (AST count), the 5 min staging TTL (`STAGING_TTL_SECONDS=300`), and >12 items
  (`_MAX_SUGGESTIONS=12`).
- boost_drift_replay.py: production horizon 24 h and the 1.0480 anchor. backtest.py: 17:00-23:00 burn indices, 22:00-06:00,
  and 750 L. arch_score_head.py: 4+7 parameters.
- card.mjs against card.js: PICKER_MAX_OPTIONS 200, the 1..168 hours message, SETUP_W 720 vs the 900 px stub, SETUP_PAD 16,
  HISTORY_SPAN_MS 48 h, HISTORY_CHUNK_MS 12 h, TEMP_AXIS_MIN_SPAN 2, stale 3x interval with a 90 min floor, fills 16/10/18 %,
  TARGET_MIN_PX 24, six card languages, four/five tab lists.
- docs/img: 2026-01-16 is a Friday; ember contrast 6.48 / 5.12:1 (recomputed by WCAG formula); badge r=10.
- Harness docstrings: every `RESULT <name>` a docstring promises is printed (templated families included); every argparse/argv
  default stated (`--ftol 1e-9`, N=3, `--days 4 --seed 3881`, 120, 4000, `v7.0.0..origin/main`, 3000/seed 0/seed 1/140).

## Unverifiable (19)
These are out-of-tree sources cited by branch or SHA: PROMPT.md, BLOCKED.md, BODY.md, HARMONY.md@6aea0d10,
DESIGN.md@7bca8ab36b, ev/reviewer_*_props.py@04e5bcfca3, coopt_probe.py, gate_sim.py@1371a0a6, and card_shapes.mjs@9d8a979823
(x3, in finding 2). The list also includes assistant.py:34's "design.md section 3": no tracked design.md belongs to the AI
setup assistant, although the 50/10 count holds.

## Gaps
- Issue references (#NNNN) were not checked for existence, because gh and GitHub are out of bounds for this seat.
- The ~1000 harness docstring units carry historical measurements ("Measured at <sha> ... RESULT x=n"). Those are only
  reproducible at their old trees. They were rowed true on name resolution and not re-run.
- For C1, most claims were checked only for name resolution or number adjacency. The ~60 hand checks are the deep subset.

## Leads (outside this seat's cells, no finding)
- tools/audit/text_ledger.py `scan_c_like`:
  - (a) Unit line numbers drift in .mjs. tests/card.mjs units sit up to ~80 lines above their real line (e.g. unit line 7625
    is real line 7666). comment_ratchet.py's docstring already notes this.
  - (b) A `//` inside a regex literal is read as a comment, so `tests/card.mjs#e96fa5ec7f` (x3) is a code fragment rowed as a
    comment unit.


### c3.summary.md

# D5 sub-seat c3: chunk3 (step M4, comment units)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. The chunk covers six files: tests/closure.py (352), tests/card_browser.mjs (130), tests/ci_ratchet.py (91), tests/case_select.py (86), tests/card_rig.mjs (47), tests/card_drift.mjs (31).

- Units in the chunk: 737. Rows written: 737 (out/ledgers/c3.tsv, 7 columns, in chunk order).
- Claims: 406, of which 388 true, 15 false, 3 unverifiable. No-claim: 331 (section rules, noqa tags, pure descriptions with no named identifier or quantity).
- Where a claim row's check is "git grep -F / git ls-files on named identifiers", only C2 resolvability was executed. 195 INERT_EXCEPT notes in closure.py are rowed against one executed check: every INERT_EXCEPT entry sits in a tests/closures.json closure (195/195).
- Findings: 8 (out/findings/c3.jsonl). Each harness under out/harnesses/c3/ was run before and after its perturbation, and every reading moved.
  1. C1, card_drift.mjs: the process-wide pattern counter (:851) and the layoutEditor version (:157). 2 statements.
  2. C1, card_browser.mjs: "7 cells per state" against the 9 that p9Grid builds, and the page list missing Health. 2 statements.
  3. C1, across files: importer lists for card_rig.mjs and throwaway_git.py each omit one importer (card_rig.mjs:1, closure.py:207, closure.py:215). 3 pairs.
  4. C1, closure.py: the docstring's reach counts (six; fourteen of sixteen) against 8 and 37 of 43; "_is_header_corpus (five)" against len(parts) == 6; tools/audit/ and .claude/ prefix claims for files now under dev/. 8 statements.
  5. C2, closure.py: missing paths tools/audit/w5-partition/coverage_tree.sh (x2) and dev/audit/rounds/round4/D11/governance_cost.py. 3 paths.
  6. C4, closure.py: two notes about entries that have left INERT (:319 and :438-475). 2 units.
  7. C5, ci_ratchet.py: 24 sentences over 40 words.
  8. C5, closure.py: 87 sentences over 40 words in 70 units.

## Non-findings (checked and held)
- card_drift.mjs: the viewBox scale (stub width 900 over SETUP_W 720, so 1.25), the SELF-COMPARISON rule, merge-base, run.sh:595 --claims-only, the 400-sensor fixture.
- card_rig.mjs: has_entity_name, the 30-minute DEFAULT_OPTIMIZATION_INTERVAL, every env_drift.py symbol it cites, the exclusions in run.sh:517 and closure.py:212.
- card_browser.mjs: the contrast arithmetic (bounds 0.1833 and 0.2272, overlap 0.1348..0.300, #888 at 3.545:1), ACCENT_READABLE/MUTED_READABLE, the 44 px coarse floor, deviceScaleFactor 4, the 287/359/360/860 px figures, the HPO_BROWSER_SCOPE rules, the reach grid (375/360/320/1280 x en/sv x savings/plan).
- ci_ratchet.py: PUSH_WINDOW 16, WINDOW_LIMIT 45, FETCH_ATTEMPTS 4, OTHER_WORK_FRACTION 1/3, PROBE_REFERENCE_S, REPORT_ONLY, gh_read's 4 attempts, the files it cites.
- case_select.py: the CLI verbs, run.sh:372, HPO_CASE_SEED set only on PRs (tests.yml:469), FRACTION 0.3, the draw formula, case_closures.json in INERT.
- closure.py: LANE_CAP 3/4, orphan_files() == 0, the AUTOFIX_QUIET statuses, the SECONDS_BAND/TIMEOUT_SCALE twins, NOT_A_TEST membership, the dst_checks subprocess, the SURVIVORS and drain_pool names.

## Gaps
- Issue numbers (#nnn), CI job and run ids, and historical measurements (wall minutes, 55 scenarios, sha256 values pinned to 48f4263) were not checked. That needs GitHub or a re-run at an old tree. Three units are marked unverifiable: card_browser.mjs:2390 names Playwright 1.49 while 1.65.2 is pinned; closure.py:1809 and :1845 hold measurements pinned to 48f4263, and thermal_model.py:2683 no longer holds the probed line.
- C3 and C4 were judged by reading only. Apart from the closure.py C4 harness, no further C4 instance was raised: most history-heavy units in ci_ratchet.py and closure.py still carry a reason, so deleting their history would lose a constraint.
- C5 sentence splitting is heuristic. Usage and table lines are dropped and bullets split, so the counts lean low.

Exposure: none beyond the six test files, the card source and the governance briefs. No security or privacy matter was met.


### c4.summary.md

# c4: D5 finder sub-seat, step M4 (comment units), chunk 4

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Files: tests/comment_ratchet.py, config_flow_steps.py, coverage_ratchet.py, cycle_lane.py, debug_collect.py, delivery_status.py, deployment_shape.py, derive_closures.sh, doc_claims.py, dom_stub.mjs, dst_checks.py, features_actuation.py.

- Units in chunk: 1239. Ledger rows written: 1239 (`ledgers/c4.tsv`, 7 columns each).
- Claims: 589. No-claim: 650 (noqa directives, banners, and short descriptive prose naming no identifier, path or quantity).
- Verdicts: true 554, stale 14, false 4, unverifiable 17.
- C5 tag: 112 units carry `C5:sentence>40w` in the result column (tests/comment_ratchet.py:long_units).
- Findings: 6 (`findings/c4.jsonl`). Harnesses are in `harnesses/c4/`. Every harness's number was measured at baseline and again after its perturbation, and each one moved.
  1. C5: 112 long-sentence units across 8 files (112 -> 111 after splitting one sentence).
  2. C2: 13 unresolved references (dead paths, commit ids that are not objects, a `_entity` helper that does not exist) in config_flow_steps, doc_claims, delivery_status and features_actuation (13 -> 11).
  3. C1 config_flow_steps.py: 6 stale statements ("fifteen" options steps vs 25; config_flow.py:2658 vs 3849; a grid_fee import that is gone; 2025.2.0 floor vs hacs.json 2025.6.0) (6 -> 5).
  4. C1 doc_claims.py: "seven claim shapes" but nine are listed; "no test comment" but the ratchet also covers production (2 -> 1).
  5. C1 coverage_ratchet.py: "Three numbers" but coverage_budgets.json has 5 numeric rows (1 -> 0).
  6. C1 cycle_lane.py: "the floor is 2x" but 16384 = 1.95 x 8406 (1 -> 0).

## Checked and held (non-findings)
- Every backticked identifier in the chunk (445 names) resolves as a code name in the tracked tree. The match ignores the unit's own comments: each name appears in code somewhere, either in its own file or elsewhere. The one exception, `_entity`, is reported under C2.
- Constants and arithmetic match the code: comfort defaults (const.py); FakeConfig at 59.33/18.07; PLAN_STALE floor 90 = 3 x 30; LEAK_MIN_CHARS 6; MODE_LAST_GOOD 180; SNOW_ROOF_DAYS 2; ECHO_GRACE_S 20; FAULT_HOLD_AFTER 10 < 11; RETRY_MINUTES; COLD_RAIL_C -10; RESUME_*_K; DAYS_PER_STEP 3; the one-home thresholds (12 words, 5 lines, 0.6); layer_violations 2 with its two glue modules; STALE_AFTER_COMMITS 12. Every Europe/Stockholm DST sum in dst_checks.py checks out (2026-03-29 and 2026-10-25 transitions, -3540 s, 62 min, 1.67 h, 3.68 kW).
- cycle_lane: 5 LABELS, WARMUP 1, MEASURED 4, 5 ARMS. deployment_shape: exactly three closures reach every package file, the seam signatures match, and process_worker.py is launched by path. derive_closures: the cheap arguments for golden.py and env_drift.py match. dom_stub: 900x400.
- config_flow_steps.py run: rc=0, flow_checks_covered=815/815. Its docstring's expected RESULT lines (25/25, round trips 1) hold.

## Gaps
- Issue and PR references (#NNN) are not checked: gh is forbidden. Units naming them are rowed true on their other content, and the result column says "issue refs not checked".
- Historical measurements (CI run ids, past counts such as 95.0016 %, 411 markers, 662/652) have no tree artifact. They are rowed `unverifiable`.
- Upstream paths and paths in other repositories (HA helpers/selector.py, data_entry_flow.py, js-xss lib/default.js, the tuya_heat_pump yaml) are rowed `unverifiable`.
- Descriptive prose naming no identifier, path or number was triaged no-claim, so it was not executed against code. C3 and C4 were judged by reading only. Some units are history-heavy (for example config_flow_steps.py L273 and L3403, the delivery_status.py docstring, doc_claims.py L1206), but none reached a clear more-than-half history share without losing a reason, so no C3 or C4 finding was raised.
- Exposure: comments cite earlier finding ids (D4-s2-*, D10-s*, D14-s1-01 and others) and round names. They were read as context only.


### c5.summary.md

# c5 (D5, step M4, comment units) summary

Chunk: out/chunk5.tsv, 1303 units (1032 comment, 271 docstring) across tests/features_cycle.py,
features_dhw.py, features_inputs.py, features_model.py, features_plan.py, features_surface.py and
finite_boundary.py, at baseline 20d2f3a9e5.

- Rows written: 1303 (out/ledgers/c5.tsv), one per unit.
- Kind: 1165 claim, 138 no-claim (noqa/pragma markers, rule lines, three section titles).
- Verdicts over claims: true 1144, false 7, stale 6, unverifiable 8.
- Findings: 8 (out/findings/c5.jsonl), every harness run at baseline and under its perturbation;
  all moved.

## Method
- Unit text was taken in full from the tree (the TSV cuts it at 200 chars): the '#' run at the line,
  or the AST docstring at the line.
- Executed checks: each of the 7 scripts was run at baseline with PYTHONPATH=tests/hastub (all pass:
  cycle 3, dhw 29, inputs 157, model 256, plan 354, surface 828, finite boundary 138). A comment
  describing the check it sits on is judged by that run.
- An identifier census over every code token of the tree (comment lines excluded) found 2 unit
  identifiers no code uses: _hot_water_score (a finding) and _attr_native_value (upstream HA, so
  unverifiable). module.symbol pairs were checked against their module. The 42 issue numbers cited
  all appear in git log or the tree.
- Named constants and counts were read off the code (rows carry the grep).
- A mechanical sentence count (>40 words, dashed section titles excluded) was run over all 1303 units.

## Findings (one line each)
1. C1 features_surface.py:1912: "the gated set ... is the eight"; services.py registers ten admin actions.
2. C2 finite_boundary.py:3035-3080: five I1-pin file:line citations no longer hold the cited code.
3. C1 finite_boundary.py:12/1650/3095: the docstring says "two arms"; the file has Arms 1-6 + I1, and two sections are headed Arm 5.
4. C5: 16 units have a sentence over 40 words (14 in finite_boundary.py, features_dhw.py:1, features_plan.py:5682).
5. C2: three references resolve to nothing: (_hot_water_score) features_plan.py:6842, bare ":492" features_plan.py:7149, "W1067-G7b-1's table above" features_surface.py:558.
6. C1 features_plan.py:4328: "losing to a fixed 20 °C"; battery.py uses the configured tank/buffer room.
7. C1 features_plan.py:1: the "The spans here:" docstring list names 5 of the 24 R.section spans.
8. C4 features_model.py:3845: 2 of the 3 sentences are history.

## Non-findings (checked, and they hold)
- "All 17 _learning_frozen callers" (features_inputs.py:2499): 17 `._learning_frozen(` call sites in production.
- The "nine non-finite spellings" (finite_boundary.py:1): NONFINITE has 9 entries. store.ABSURD = 1e15 (">= 1e15").
- Constants named or quoted in comments match the code: WOOD_TANK_MIN_MARGIN 2.0, approach.MIN_COUNT 3, CAPACITY_FLOOR_FRACTION 0.6,
  _SELF_PRICED_ROUNDS 3, RING_SIZE 8, BIAS_BAND_C, BIAS_TRIP_DAYS, frost-hold default 2.0 °C, COP_READING_RANGE (0.5, 10),
  room-source 4 h step cap / 12 h flag staleness / TAU and COEFF ranges, optimization interval 10..120 step 5,
  mode-leg default 10 and cap 15, pairs_interval 2.0 h, FREQ_WRITE_MIN_INTERVAL_S 300 s, six translations.
- The commit-pinned line citations at features_plan.py:7198 resolve at dc0facbae7 / 7544061f.
- scenario_savings.py:649 is the `continue` that features_surface.py:6312 names.
- The defrost stub band -5..5 (features_model.py:77) is the stub's own band (production's is 0..5), so it is true of the code it sits on.
- C3: no unit restated its statement outright. The short labels name a block's subject, or values the literals do not show (6.25 h, tau 0.625 h, worked arithmetic).
- C4: other history-bearing units (features_model.py:3744, :3836, features_plan.py:3528, :587, :6939) give the history as the reason or keep it to half or less.

## Gaps
- Upstream Home Assistant behaviour is not in the tree, so 8 claims are unverifiable: the on_unload order, the bus one-shot pop, the 2026.11 climate API, the 2026.3 UnsupportedStorageVersionError, Store._load_future, SensorEntity internals.
- Behavioural claims that describe a check are judged by that check passing at baseline. They were not each re-derived independently of the script.
- Relative references in moved spans ("above", "below") were checked only where a named anchor exists (W1067-G7b-1). Others may share finding 5's moved-text cause.
- C4 is judged by the criterion's sentence split. The harness's past-tense classifier stands in for that judgement, and it was applied only to the reported unit and its null.
- Security/privacy items found: 0.


### c6.summary.md

# c6 summary: D5, step M4, comment units (chunk6.tsv)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Files: 182 (tests/frontend.py, tools/audit/archscore/**, tools/audit/round4/D11/{d11lib,governance_cost}.py, tools/audit/seat/a1_dispatch_arms.sh .. ci_priority.py).

- Units in chunk: 1249. Ledger rows written: 1249 (out/ledgers/c6.tsv, 7 columns, no row skipped).
- claim: 1073; no-claim: 176 (section dividers, noqa/shellcheck directives, `mut:` markers, labels of 3 words or fewer, file placeholders).
- Verdicts over claims: true 1044, unverifiable 24, stale 3, false 2.
  - false: 12b_combined_without_06.py docstring; score.py's weight rule.
  - stale: bus.sh:34 and bus.sh:1287 (dispatch "refuses" a head with no delivery row); governance_cost.py:8-11 (list of governance.yml jobs).
  - unverifiable: 4 that name untracked files (C2), plus 20 historical figures not re-derived (red-team before/after counts, past timings).
- Findings: 6 (out/findings/c6.jsonl). Every harness was run on the baseline and on its perturbation, both readings quoted:
  1. C1: 12b_combined_without_06.py's docstring lists attempt 06, which the script does not run (combined_doc_mismatch 1 -> 0).
  2. C1: score.py states w = log2(1 + class cost), but the code shares the cost among the class's metrics (score_weight_rule_mismatch 2 -> 0).
  3. C1: bus.sh says dispatch refuses a head with no delivery row; dispatch() reads no row (bus_stale_row_claims 2 -> 0).
  4. C1: governance_cost.py's docstring lists the wrong governance.yml jobs (gov_doc_mismatch 2 -> 0).
  5. C2: 5 file names that no tracked path carries (new_metrics.md, name_sort_families.py, family_check.py, search_relabel.py, capacity_refresh.py) (5 -> 4).
  6. C5: 159 sentences over 40 words in 50 files (bus.sh 40, layering.py 13, card.py 10) (159 -> 158).

## Non-findings: checked, and they held
- beat_jobs.py ROWS: all 23 `[interval_s]` values match beatd.jobs.json. ROSTER_PASS_BUDGET_S and DARWIN_PASS_BUDGET_S are at most half their rows' timeout_s. carry_fold LEASE_WAIT_S = 960 = 900 + 60, as its comment derives. CI_ATTEMPT_ALARM is 20 and tools/ci/gate.py ATTEMPT_CAP is 45.
- beatd.py docstring: KILL_GRACE_S 10, class_wait_s default 60, rc 75, 0.6 s retry, refLockTimeout 30000, watch interval_s >= 60.
- Thresholds and defaults: bottleneck_check (all 6 THRESHOLDS, WORSE 0.25); body_patch read-back (3 tries, 2 s); agy_cloud_health (15/90/10 min); agy_cloud_admin_merge (ruleset 23698884); agy_sync (24000 bytes); agy_capacity_sample (0.1, 5.0, 1e9); autofix_statuses (3 pages); ci-watch (POLL_S 240); ci_critpath (max-reads 200, page 100); ci_priority (range(3), four tiers, three readers); churn_guard (score 30/10/3/2, windows, NO_DRIVER); bus.sh (min-age 2 h, every 60 s, postBuffer 500 MiB, four watched families).
- archscore: corpus has 45 rows; card WINDOW 20 and RULE_TOKENS 7; gate MIN_REASON 30; structure DUP_MIN_NODES 30; vector.py's structure functions exist; ARCHSCORE_ABLATE; PINNED and _lib's baseline are both 7952d8f9. The perturb docstrings' coordinator.py line references (648, 801, 4356/4555, 5189, 5708) and the 264-name const import all hold at the pinned tree.
- d11lib.utc example: it returns the stated string.
- Every backticked identifier in every unit resolves somewhere in the tree (`git grep -wF`, 0 unresolved).

## Gaps
- C3 and C4 were judged by reading only, with no harness. No unit was filed under them. The closest C4 case is 04_dup_noop_interleave.py:24, a provenance-only comment that half-restates the JUNK entries. I judged it too weak to carry a harness.
- Most "true" claim rows rest on the identifier-resolution check plus a reading of the code next to the unit. Per-unit execution was done only for the numbers, defaults and paths listed above.
- Historical figures (red-team before/after counts, measured timings) were not re-derived. They are marked unverifiable.
- The `tools/audit/seat/a1_dispatch_arms.sh` EXPECTED RESULT was not run (it needs a fixture batch repo and refs).
- Ignored `__pycache__` directories exist under wt/ (some may predate this seat). No tracked file in wt/ or wt-c6/ is modified (`git status --short` is empty for both).


### c7.summary.md

# c7 summary (D5 M4, comment units, chunk7: 32 files under tools/audit/seat/)

- Units in chunk: 1987 (1484 comment, 503 docstring). Ledger rows written: 1987 (`out/ledgers/c7.tsv`, header-less, 7 columns).
- `text_ledger.py check --dim D5` (ledger with a header prepended) over the chunk's 32 files: claims=877, true=860, false=10, stale=1, unverifiable=6, unrowed=0, orphan=0, malformed=0.
- How claims were checked:
  - 67 hand-checked rows (`c7/manual.tsv`): numbers, defaults, line references and counts, each checked against the code with a grep or sed of the constant or call, or an executed run (variables() in cloud-setup.sh, arithmetic).
  - 810 rows check resolvability only (C2): every backticked or snake/UPPER identifier, call() and file name the unit names was searched for in the tree.
  - 1110 no-claim rows: section rules, `noqa`, `mut:` markers, argument-shape notes, and prose that names no checkable identifier or quantity. These were read against their code but not executed, so they are no-claim, not true.
- Findings: 3 (`out/findings/c7.jsonl`). Every harness moved under its perturbation; both readings are quoted in the finding.
  1. C1: `never-empty:` comments state counts the code contradicts. cloud-setup.sh has 7 comments saying "seven-line" where variables() prints 8 lines. cloud_relay.sh:2085-2086 say "three words on line 1315" where `hid` is assigned 4 words on line 2084. RESULT 9.
  2. C1: two merge_train.py constant comments are wrong. The POLL_SECONDS comment says reads come every 5 min and 24 reads take 2 h, but wait_ci sleeps 240 s, so 24 reads take about 96 min. The "These three" comment above RULESET describes PR_ONLY, which is now (). RESULT 2.
  3. C5: 316 sentences over 40 words in 27 files; merge_train.py has 165 of them.
- Checked and true (notable): ci_rerun (MAX_ATTEMPT 6, cache 600 s, timeout 300 s), ci_supersede (300 s, 10 s slice), the cloud_dispatch pacer arithmetic (340, 3440 < 4000, PART_CARRIES 5, PART_FOLD 2, 240 s), every cloud_relay default stated in its header (120, 3, 1800, 21600, 900, 7200, 172800, 5400, 3600), the ledger aging (4 h, 12 h), STALL 90, RECORD_OWED 30, gh_read's 4 reads at 5/15/45 s, the corpus_mirror GraphQL batch cost (30 x 104 / 100 = 31), finder_overlap's estimate example (3.5, 0.5), liveness defaults (120, 30, 15), merge_train HOLD_POLLS (6 x 300 s = 30 min), MAIN_MOVED_TRIES 3, polls=24 is about 5832 s, CODE_RUN_DEADLINE 30 min equal to ci.yml's largest timeout-minutes.
- Unverifiable (6): names outside the tree (the hiway-kit plugin scripts, daemonize's historical /tmp launchers, hpo_exec's replaced hooks, train_guard.sh); the image's uv 0.8.17; `plan/ci-layout EXECUTION.md` (merge_train.py:405, also ci_probe.py:19 `plans/ci-layout`). That last one is in neither the tree nor the local refs; an origin ref was not checked offline.
- Gaps and limits:
  - C3 and C4 were judged by reading only. Some units are history-heavy, e.g. cloud_dispatch.py:375 `CARRY 8 (P437 C2): 13 of 160 ...`, daemonize's WHY paragraph and merge_train.py's incident narratives. No C3/C4 finding is filed, because no harness separates history from reason without judgement.
  - Behavioural prose with no identifier or number was not executed (see the no-claim note above).
  - text_ledger's own line numbers for cloud_relay.sh drift by 2 around line 2083: the units are listed at 2083/2084 but sit at 2085/2086. This is noted, not filed.
  - The C5 counter counts an enumeration under a colon (for example a "* item; * item" list) as one sentence. A stricter reading that excludes lists gives a lower count; 88 of the 316 are over 60 words.
- Security/privacy items: 0.


### c8.summary.md

# c8 summary: D5 chunk 8, step M4 comment units

Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Files: the 12 `tools/audit/seat/` files of chunk8.tsv
(moved_paths.py, mutant_run.py, offline_spy.py, open_driver.py, open_driver_selftest.py, open_pr.sh,
orchestrator_tick.py, outside_intake.py, outside_intake_selftest.py, owed_unactioned.py, owed_watch.py, owner_only.py).

- Units in chunk: 649. Ledger rows written: 649 (`out/ledgers/c8.tsv`, 7 columns each).
- Claims: 563. No-claim: 86 (bare `noqa: CODE`, `mut:` tags, section rulers, two-word arm labels).
- Verdicts: true 556, false 5, stale 0, unverifiable 2.
  - false: open_pr.sh:2 (names the script openpr.sh); open_driver.py:2 (the SKIPPED list omits `batched`);
    orchestrator_tick.py:2 (the usage --only list omits ETA/STATE/REPLAN/CARRY, and --grace-hours is
    parsed but never reaches Tick); orchestrator_tick.py:2408 (BRIEF_PATH needs no extension or
    trailing slash); orchestrator_tick.py:2413 (the "docstring example" line is an orphan on STOP_LINE).
  - unverifiable: offline_spy.py:45 ("the slowest file measured took under a minute": no record in
    the tree); owner_only.py:466 (cites ev/repro_probe_r2.txt, which is not in the tree).
- Findings: 4 (`out/findings/c8.jsonl`). Each harness was run at baseline and after its perturbation,
  and both readings are quoted in the finding.
  1. C1 orchestrator_tick.py: four contradicted comments, one of them a code defect (the --grace-hours flag is not wired): 4 -> 3.
  2. C1 open_driver.py: the SKIPPED list omits `batched`: 1 -> 0.
  3. C2: comment file names that resolve nowhere (openpr.sh, ev/repro_probe_r2.txt): 2 -> 1.
  4. C5: 83 sentences over 40 words across the 12 files (orchestrator_tick 33, mutant_run 15): 83 -> 82.

## Non-findings (checked, held)
- C2 sweep over every path token (`paths.py`), every R/P id and module.attr token (`ids.py`), and every
  backticked or snake_case identifier (`bt.py`, git grep -w): apart from finding 3, everything resolves.
  ref_or_sha and verdict_age_min are parameter placeholders. gh_read.conditional_get, ledger.refused_order
  (tools/audit/seat/ledger.py:381), open_driver.order and the owed_watch.* functions all exist.
- Numbers checked against code: mutant_run FORKCAP 256, 0.5 s poll, 3x/60 s/600 s timeouts, PR_SET 36/37,
  the 5 s polls (50 x 0.1 s), and tests/mutation_table.py TIMEOUT_SCALE=3. open_driver backoff 30 min
  doubling to a 2 h cap, 3 tries, cap 2, STARVED past 2 h. owed_watch GRACE_MIN and exit 0/2.
  owed_unactioned TTL 1/12, ID_FLOOR 7, and REVIEW STALLED 90 min (ledger.STALL_MINUTES).
  orchestrator_tick: HEARTBEAT 480 s (2x = minute 16), UNRECORDED_SCAN = 4 x CAP_MERGES, CAP_CLOSES 10,
  CAP_ISSUES 15, BODY_GRACE 1 h, STALL_AFTER 20 min, BRIEF_CAP 5, behind-max 25, log tail 5, and WIP cap 6
  / coordinator cap 2 (pr_cap.py). moved_paths: self-test count 12, exit always 0.
- Cross-file claims held: governance.yml runs outside_intake --self-test (:521) and carries the selftest
  drift-step literal; tests.yml writes 'ci: pin killed mutants'; .claude/workflows/audit-find.js and
  audit-verify.js run `owner_only.py probe` and throw unless it exits 0; sweep_gantt.py and
  verdict_audit.py read owed_watch.fire_stamp.
- C3 (restatement): no unit judged a pure restatement; the short trailing comments give a reason.
- C4 (history over reason): history-heavy units were read (orchestrator_tick 3877, 4103, 4298; open_pr.sh
  52, 99; the WHY THIS EXISTS paragraphs). Each keeps a reason or constraint, or holds history in under
  half its sentences, so none failed C4.

## Gaps
- Issue and PR numbers (#N) cited in comments were not resolved: running gh and reading GitHub are out of bounds.
- The C5 harness counts a list item of more than 40 words as one sentence. Usage lines, rulers and
  trailing comments are split off first. The count is an upper bound only to that extent.
- Security/privacy: none found in this chunk.


### c9.summary.md

# D5 sub-seat c9: chunk9 (step M4, comment units) summary

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. The chunk covers 22 files: tools/pr/* (21 files) and tools/release/stamp.py.

## Counts
- Units in chunk: 1311 (1058 comment, 253 docstring). Ledger rows written: 1311 (`out/ledgers/c9.tsv`, 7 columns, no malformed rows).
- kind: 1158 claim, 153 no-claim. The no-claim rows are pragmas (noqa, shellcheck, mut:), rule lines, labels of 3 words or fewer, and 6 parser artefacts (see Leads).
- Verdicts: true 1144, false 7, stale 6, unverifiable 1.
- Findings: 5 (`out/findings/c9.jsonl`). Each harness is in `out/harnesses/c9/`, and each one moved under its perturbation; both readings are quoted in the finding.
  1. C1 tools/pr/ci_predict.py. The JOB comment names `ledger` as the one value gate.REQUIRED does not pin; the executed check says it is `instrument`. The docstring says "28 tracked files cite" the root-cause contract; 81 do.
  2. C1 tools/pr/prepr.sh. The comment says "five copies" of the prompt block; fragments_sync.mjs finds 4. It says mutant_run applies "five operators" to an added line; the code applies 6.
  3. C1 tools/release/stamp.py. The comment says "the same three regexes"; there are 6. The module docstring lists the record-class files and says "and nothing else", but the code also accepts the dev/programme/ paths.
  4. C2 (across files, one enumerating rule). 8 citations point at paths, documents or numbered items the tree does not hold.
  5. C5 (across files, one enumerating rule). 327 sentences run over 40 words.

## Ledger rows false or stale with no finding of their own
- tools/pr/ci_predict.py:2 docstring (false). "Two more run CI's own command" is followed by four arms. "`--body` adds a fifth arm" is wrong too: ARMS holds 15. The harness does not cover this row; it is recorded in the ledger only.

## Non-findings (checked and held, by executed check)
- codeql_scope write_stand_in/check_extracted return codes; depgraph exit codes.
- cancel_superseded's "up to 50 s" (6 polls, 10 s apart); MAX_PAGES/PAGE.
- prepr_receipt MAX_TREES=64; prepr ancestry TTL/settle defaults of 3600 s; MUTANT_MAX 40; the "four slots"/HEAVY_SLOTS=4; claims_spawns at 40 vs 4.
- stamp: GATE_RUN_LIMIT 5; FLUSH_* constants against nightly.yml's timeout-minutes 10 and ci_budgets' critical_path_minutes 23.574; gh_read sleeps 5/15/45; release.yml attempts=5; the register dir round4/D6.
- app_approve: READ_TRIES 4 and READ_SLEEP 5; the key-file names agree across app_approve.sh, app_comment.sh and app_mint.sh.
- app_push: http.postBuffer=64m. merge_main_bot: 100 per page, 10 pages. gh_comment: MAX_BODY 65536.
- governance.yml runs four r10_*_mutants drivers; briefListing reads two directories; tools/pr/ is INERT in tests/closure.py; pr_exit_trap exists.
- Every backticked identifier in the chunk resolves under `git grep -w` (201 of 201). Every decision number cited (0009, 0010, 0011, 0013, 0016, 0017) exists.

## C3 and C4
- C4: no unit met the strict test (history sentences over half the unit, and deleting them loses no reason). A heuristic pass flagged 14 units. On reading, each one mixes its incident account with the constraint the incident shows, or the "history" is a citation id rather than a narrative.
- C3: the "fail closed on X" labels in gh_comment.py:129-146 come closest to restating the code. Each one names the refusal class rather than the literal, so no C3 finding was filed.

## Gaps
- C1 was executed only for units that state a number, a default, an exit code, a path or a named symbol (about 45 rows carry their own command). The other claim rows were checked by reading against the code they sit on, plus the mechanical scans (identifiers and paths resolve, sentence length). Their ledger command says so. The behaviour they describe was not re-executed one unit at a time.
- Issue numbers (#NNNN), proposal ids (P123) and run or comment ids were not checked: the seat has no GitHub access.
- text_ledger's line numbers drift by 2 inside prepr.sh after about line 4800 (unit 4857 is file line 4859). The ledger keeps the unit lines; finding evidence uses file lines.

## Leads (outside the cells, not findings)
- tools/policy/policy_lint.mjs:2429 has the same "same three regexes" comment over six regexes. Owner: the D5 seat for tools/policy.
- tools/audit/text_ledger.py (`scan_c_like`) reads a `#` inside a shell parameter expansion or quoted string as a comment start. This produced 6 non-comment units: app_approve.sh:258 and 1792, prepr.sh:150, 155 and 167, push.sh:559.

## Exposure
- A `git grep RECORD_CLASS_RES` without a pathspec printed lines from dev/audit/rounds/round11/D5/s6/{FLAGS.tsv,LEDGER.tsv,REPORT.json,REPORT.md}. Those lines are an earlier round's record of the stamp.py RECORD_CLASS_RES and tools/audit/README.md citations. After that, every grep excluded dev/audit/rounds. Finding 3 and the stamp.py rows of finding 4 were re-derived here by executed checks. The earlier finding id or text was not used.
- Comment ids (D11-s1-02, D13-s1-02 and others) seen in the code were treated as context.


### d1.summary.md

# d1 — D5-s2: M2 structure + M3 part A content (baseline 20d2f3a9)

## M2 structure (ledger out/ledgers/d1-m2.tsv, 466 rows = every outline-s2.tsv row)
- Rows: 10 document, 227 heading, 229 link (111 internal file, 82 anchor, 36 external = 23 unique URLs). Verdicts: 465 ok, 1 fail (docs/ecl110.md orphan).
- **Broken internal links/anchors: 0** of 202 parsed (`harnesses/d1/links.py`: GitHub-style slugs with duplicate -N suffixes and `<a id>` anchors; covers all 193 outline internal/anchor rows plus 9 `<img src>` inside `<picture>`).
- **External links:** 18 of the 23 unique URLs answer 200. 5 are **GAPS, not findings**: 4 GitHub repos (strutsfarm/ecl110, strutsfarm/heatpump_optimizer, tvofi/esphome-heating-monitor, tvofi/tuya_heat_pump), where the proxy refused because the repo is not enabled for this session; and developer.tibber.com, which returns 403 from the origin WAF (awselb) on both HEAD and GET, browser UA too. These 10 ledger rows read `ok` with result `GAP`. The pull/3372#issuecomment anchor is unverifiable (page 200).
- **Headings** (`headings.py`): 0 skipped levels, 0 second h1. 1 duplicate heading (configuration.md:59 and :1608, "Scenario savings"): the -1 anchor resolves where configuration.md:64 uses it, so it is ok and not a finding.
- **Duplicated paragraphs (S3, sha1 of whitespace-normalised blocks ≥60 chars): 0.** Duplicated table rows: 2, both in configuration.md (finding 3).
- **Orphaned docs: 1** (docs/ecl110.md, finding 4). CONTRIBUTING.md is reachable only through architecture.md; README does not link it (note for S1).
- **Stale version numbers: 0.** The HA floor 2025.6.0 agrees across the README badge, README:186/352, hacs.json and architecture.md:427. VERSION/manifest 10.4.22 is not quoted in any doc. Python 3.13 agrees with the badge.
- **Dead ends** (structure view): 0 broken-link dead ends. 1 orphaned stub page. Reader-path dead ends belong to S1 (another seat).

## M3 part A content (ledger out/ledgers/d1-m3.tsv, 1506 rows = 1496 m3-a units + 10 D5 `file` units of chunk10-d5docs.tsv as no-claim)
- Claims 168: 160 true, 7 false, 1 stale. No-claim 1338.
- Convention: 146 claim rows are symbol-currency checks. Each backticked identifier/path the unit names was looked up with `git grep -F` outside the docs, and all were found (0 missing across 300 distinct backticked strings). A `true` there asserts that the named symbols are current, not that D6's whole sentence is true. 22 rows are mechanism checks against code (listed in the ledger command column).
- Units with no symbol and no executed check are no-claim on the D5 content read; their pure claims belong to D6.

## Findings (4) — out/findings/d1.jsonl
1. S1/step 3, medium, bug: README.md:661 and :666, plus setup.md:111 (generated from supported_installs.json:86), say the saving does not subtract firewood's cost. The code subtracts the estimated firewood cost in the monthly saving (ledger.py:689) and in the 24 h saving (optimizer.py:5873). automations.md, dashboard-card.md and how-it-works.md agree with the code. RESULT stale_no_deduction_sentences 3, and 2 after the perturbation.
2. S1, low: setup.md says the finish menu has "three" answers (:23, :126, :163) and 03-menu.png shows 3 buttons, but the code builds 4 or 5 entries, as setup.md:165 and README:518 say. RESULT 3, and 2 after the perturbation.
3. S3, low: configuration.md states the weekday comfort table twice (:185 and :451). There are 2 identical rows and the other rows have drifted. RESULT duplicated_table_rows 2, and 1 after the perturbation.
4. S2, low: docs/ecl110.md is orphaned: no README or doc link reaches it, and it is a moved-stub. RESULT orphaned_docs 1, and 0 after the perturbation.

## Tagged for D6 (claims, not D5 findings)
- README.md:584 names the button **Run System Identification**. The entity is "Learning Run System Identification" (en.json), and README:770 uses that name.
- dashboard-card.md:1235 lists the validated booleans as what_if, show_stats and series. The card also refuses a non-boolean show_boost or show_scenario_savings (errors.cfg_show_boost / cfg_show_scenario_savings).
- Unchecked counts: README "84 entities", "Sensors (62 total)", "29 pages" (also setup.md:330), "22 files", "31 fields of set_thermal_parameters"; setup.md "top alone read 5 °C colder", "12 kB cap", "60-second limit".
- Checked and true: 18 services, 10 admin-only, 6 languages, 8 weekly snapshots, frequency write ≥300 s, economy 1.5 K/15 °C, plan_stale max(3 intervals, 90 min), CONTRIBUTING branch regex and product file set.

## Non-findings checked and held (content/flow notes)
- README flow: Acknowledgement (:37) comes before "At a glance", and Removal (:391, ~70 lines including 22 store names) comes before Quick start. This is a reader-order note for S1, not a structural defect.
- Near-duplicates that the hash does not catch: the blueprint list in README:930-943 and automations.md:172-183 (paraphrased); README Heat-curve control and heat-curve.md; README Requirements and setup.md "Before you start". Each has a one-paragraph summary plus a link, which is acceptable.
- Wizard hot-water default off (README:545) against Quick setup default on (setup.md table): both are true (config_flow.py:3248 False; quick_setup.py:107 True).

## Gaps
- 5 external URLs unreachable (proxy or WAF), as listed above.
- M3 mechanism truth was checked by sample (22 units), not for all 1338 no-claim units. Their pure claims belong to D6.
- Security/privacy: 0.


### d2.summary.md

# d2: D5-s2 step M3 (content), part B

Universe: `out/m3-b.tsv`, the D6 units of docs/configuration.md (1555), how-it-works.md (630), heat-curve.md (137), architecture.md (85) at 20d2f3a9e5. That is 2422 units, 15 of them code fences. `text_ledger.py check --dim D6` over the four files with this ledger reads unrowed=0, orphan=0, malformed=0.

## Ledger: out/ledgers/d2-m3.tsv
- 2422 rows: 1167 claims and 1255 no-claim.
- Verdicts: true 1125, unverifiable 38, stale 2, false 2.
- 357 claims are configuration.md table rows, checked by `d2/cmp.py` against config_flow.py's `_F` registry (default and range from const.py, label from translations/en.json). All 357 match. The other 6 of the 363 labelled rows are parser artifacts: tables that are not option tables, and "100 000" spacing.
- What "true" means on the other rows: every backticked token resolves (`git grep -F`) and every figure turns up as a literal in custom_components. On top of that, the mechanism was traced by hand for each section listed under "Checked and held". Whether such a sentence is semantically true is for D6.
- The unverifiable rows are tagged `for D6`:
  - external sources: the heat-curve.md controller survey and Luxtronik measurements, and architecture.md's Home Assistant pyproject metadata;
  - single-install measurements, such as the mold floor at how-it-works.md:1037 and the Hz figures at configuration.md:858;
  - "All 84 entities" at configuration.md:324;
  - the 5 figures with no stated basis (finding 5).

## Findings: out/findings/d2.jsonl (6, grouped by mechanism, all low)
1. C1, how-it-works.md:330: the heat-loss formula leaves out the two-zone lower floor's half wind and half rain (`_zone_loss`). zones_off_doc_formula 1 -> 0 with the code perturbed.
2. C1, how-it-works.md:108: "five candidate profiles" is true for one zone only. Two zones get 6 or 7, and the space-only set has no half-headroom start. mismatches=2.
3. C1, heat-curve.md:107: "All eleven settings", but the registry has 14 (the three kind-persistent fields were added). settings_gap 3 -> 0.
4. C1, architecture.md:428: "seven of those eight" admin actions; the code has nine of ten. count_mismatch 2 -> 0.
5. C2 (no basis), how-it-works.md: 5 measured figures name no scenario or harness, and the Savings column names no reference. missing_basis 5 -> 4. Null control: the wood figure at line 959.
6. C5: 229 prose sentences over 40 words across the four files. 229 -> 228.

Each harness is in out/harnesses/d2/ and takes the tree root as $1. Both readings were run in wt-d2, which was then restored.

## The brief's example: heat_loss_kw_per_c (checked and held)
how-it-works.md:1388-1393 gets the basis right. The sysid figure is on U+L as configured (sysid.py:476-484, `_zone_heat_loss`). `heat_loss_w_per_k` publishes `house_heat_loss_effective` = (U + L x lower_floor_loss_ratio) x scale (coordinator.py:3326, thermal_model.py:611, sensor.py:2104). The doc names only the ratio > 1 direction; at a ratio below 1 the sysid figure reads above. Not a defect.

## Checked and held (code traced)
- how-it-works.md:
  - interval, horizon and grid; the 6 h refill window; the 25th-percentile settlement;
  - the 3 / 6 / +3 pricing rounds; the clamped start price of 0.1;
  - every default in "One zone or two"; the solar formula; slab merge 0.7 x (T+1) + 0.3; the 100 L store threshold;
  - DHW: 45 °C, the 48 repair rounds, the 40 °C mixed reference, inlet 10 °C, tank cooling 0.3 and 0.05-3.0 °C/h;
  - legionella: 7 days, 60 °C, 20 min, 5 days;
  - frost hold +2 °C and 1 K; input max ages (6 h, 180, 30, 60 min);
  - price shape: 5 days, [0.2, 3.0]; fee bound 10; outage 90 / 2 h / 45; cycling cost 0;
  - away: 20 °C, +1 h; cop_scale [0.5, 1.6]; derate 1.5 and 0.55-1.0;
  - ceiling probe: 12 samples, 45 days, 7 / 30 days; sweep 8 K; minimum 48 runs at P10;
  - snapshots: 8 kept, 5 days; CUSUM cap 1.5; tile refresh 6 h and 30 days; every tests/rolling.py threshold.
- heat-curve.md: ECL110 defaults and ranges, the 90 s grace, offset and persistent bands, 12/day (0-48), 60 min (15-360), +4 comfort, -2 peak guard, the 8 h bias, the lag alpha = dt/tau.
- architecture.md: the homeassistant importer set (43 of 128 modules, matching the list), 18 services, three learners importing HA, every function named under "One owner per concern", the module map against the tree.
- configuration.md:
  - 29 options pages; pump-arbiter constants (25 / 30 °C gates, 55 / 35 °C, 5 K spread, 90 / 30 min rails at -10 °C, 20 s echo, 5 min retry);
  - unload 300 s; fault hold 10 min; duty switch 3 min and 14-day half-life;
  - COP map bounds and the 7 °C Carnot reference; assistant 12 suggestions and 12 kB;
  - services: 14 accept entry_id, 10 admin, set_thermal_parameters 31 fields with their physics ranges, simulate_plan 19, apply_schedule 10, economy 1.5 / 15 °C.

## Notes, not findings
- The sweep's "lowest first" (how-it-works.md:1313): the run order is SWEEP_FRACTIONS (0, .5, .25, 1, .75). Only the first level is the lowest, and the code comment says the same, so this is ambiguous rather than wrong.
- The tank ceiling "min(70, max(setpoint, legionella))" (how-it-works.md:596) is the hard rating. The everyday limit is min(70, setpoint), which the sentence does not mention. Held true.

## Gaps
- configuration.md's long prose (Pump duty control, 771-1220) was checked on its constants, not on every branch it describes.
- tests/entities.py was not run, because homeassistant is not installed, so the 84-entity census is left to D6.
- The literal-match test only shows a figure exists somewhere in the code. It does not bind the figure to the sentence.
- Security / privacy: 0 items.


## Steps M1/M2/M3 outside the docs

- M1 (reader paths) is seat D5-s1's for README/docs (index 0, slice 1). In my slice M1 applies to dev/audit/harnesses/** (s2), s5 and s8 cells: `text_ledger.py outline --seat D5-s2|s5|s8 --repo . --ref HEAD` prints 0 `document` rows for those cells (the 466 s2 rows are all README/docs), so M1/M2/M3 universe there is 0 (universe=0 examined=0, closes).
- M2/M3 for README.md + docs/** (s2) are covered by sub-seats d1 (M2, M3 part A) and d2 (M3 part B).

## Leads (outside slice cells) and exposure, relayed from sub-seats

- c9 lead: tools/policy/policy_lint.mjs:2429 carries the same "three regexes" comment over 6 regexes (seat D5-s10).
- c9 lead: tools/audit/text_ledger.py scan_c_like reads `#` inside a shell parameter expansion or quoted string as a comment start (6 non-comment units in tools/pr).
- c9 exposure: one unscoped git grep printed lines of dev/audit/rounds/round11/D5/s6 naming the stamp.py RECORD_CLASS_RES comment; later greps excluded dev/audit/rounds and the finding was re-derived by its own harness.
- c2 lead: tools/audit/text_ledger.py scan_c_like drifts unit line numbers in .mjs files (up to ~80 lines in tests/card.mjs) and reads `//` inside a regex literal as a comment (tests/card.mjs#e96fa5ec7f is a code fragment).
- c2 lead: tests/comment_ratchet.py in_scope does not measure dev/audit/harnesses/ or docs/img/, so long comment sentences there are unratcheted (148 units over 40 words in dev/audit/harnesses/).
- c1 lead (D3/D11, not D5): dev/audit/harnesses/pr_contract_shapes.py:86 raises KeyError at the baseline (governance.yml has no pr-contract job); dev/audit/harnesses/r10_cop_gate_vent.py:423 calls `_fold_flow_lift` with 2 arguments where it takes 3 (TypeError in that arm).

## Seat ledger closure (M4), run by the seat at the baseline root

`python3 tools/audit/text_ledger.py check --dim D5 --plant --seat D5-<s> --repo . --ref HEAD ledgers/D5-<s>-M4.tsv`:
- D5-s2: units=2315 rows=2315 claims=1648 true=1576 false=1 stale=7 unverifiable=64 unrowed=0 orphan=0 malformed=0; plant_refused=0 in README.md (see lead below). Re-run with an explicit file list led by a harness file: plant_refused=1 in dev/audit/harnesses/agreement_two_pr.mjs, unrowed=0 orphan=0.
- D5-s5: units=4551 rows=4551 claims=3089 true=3044 false=20 stale=8 unverifiable=17 unrowed=0 orphan=0 malformed=0 plant_refused=1.
- D5-s8: units=5008 rows=5008 claims=3249 true=3146 false=30 stale=22 unverifiable=51 unrowed=0 orphan=0 malformed=0 plant_refused=1.
- Lead (instrument, outside cells): `text_ledger.py check --dim D5 --plant --seat D5-s2` plants its sentence into the seat's first file, README.md, which D5 rows only as a `file` unit, so the plant yields planted_units=0 and the null control is vacuous for any D5 seat whose first file is Markdown.

## Independent re-run

The seat re-ran every finding's harness at the baseline after all sub-seats returned: each printed the baseline RESULT its finding quotes (one command carried a literal `[--list]` placeholder, removed; it then printed long_sentences=316 as quoted). Perturbed readings are the sub-seats' runs, quoted in each finding.

## Grouping

The C5 (sentence over 40 words) findings of sub-seats c1-c9 are merged into one finding (phenomenon: one property, the per-chunk harnesses as its enumerating rule). The docs-prose C5 (d2) stays separate: different object (README/docs sentences, not comments).

## Coverage gaps (whole slice)

- Issue/PR numbers, CI run ids and commit-pinned historical measurements cited in comments were not checked (no GitHub access for a finder); rowed `unverifiable` or true on name resolution.
- Most `true` rows rest on name/path resolution plus reading the adjacent code; executed per-unit checks covered numbers, defaults, counts, paths and line references.
- C3/C4 judged by reading; two C4 findings carry harnesses, no C3 finding.
- M3: README/docs paragraphs in part A beyond 22 code-traced units were read, their pure claims left to D6; part B pump-duty prose (configuration.md 771-1220) checked on constants only.
- 5 external links unreachable from this box (4 GitHub repos refused by the session proxy; developer.tibber.com 403): gaps, not findings.

Security/privacy (DX0) items: 0.

