# D14-s1, round 13

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Cells: the 29 open and prototype-only classes under M2, M3 and M4. All 29 were executed.

## Method

Each class got a detector run through production code or the shipped files, plus a control that must move. Six metrics were also run at the parent of the commit that fixed a listed instance.

## Findings

### D14-s1-01 (low, hygiene, N-copy-style): 23 translated strings use the rarer of two spellings of a percent, degree or number range

At the baseline 23 shipped translation strings write a percent sign, a degree sign or a prose number range in the spelling the minority of their language uses, 10 of them English.

Nothing compares a string with its siblings: tests/entities.py checks sentence case only. English has 5 unspaced percents against 7 spaced and 1 unspaced degree against 45; ranges mix hyphen and en dash in all six languages.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/copy_and_names.py` gives 23 strings
- Perturbation: --null: rewrite each delivered string to the majority spelling and count again (--perturb unspaces one Swedish percent: 24) gives 0
- Property: Within one language every string spells a percent, a degree and a prose range one way.
- Fix and barrier: Respell the 23 strings; add the pair count to the sentence-case check in tests/entities.py (under 1 s).

### D14-s1-02 (low, hygiene, N-duplicated-rule): Nine named constants are assigned the same literal in two production modules each

Nine upper-case constants carry one name and one non-trivial literal in two modules, among them TIBBER_API_URL, SCENARIO_LINE_PREFIX, PRICE_SOURCE_ENTITY and the CHANNEL_DHW/CHANNEL_SPACE pair.

Each module assigns its own copy, so a change to one leaves the other. ledger.py and scenario_savings.py both filter ledger lines by their own SCENARIO_LINE_PREFIX. KEEP_MONTHS, MODE_NONE, _SLACK and _TALLY_MAX may be separate rules that agree by chance.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/static_seams.py` gives 9 constants
- Perturbation: --perturb: one copy is taken away, as importing it from its owner would gives 8
- Property: A literal that states one rule is assigned in one module and imported elsewhere.
- Fix and barrier: Import the five one-rule constants from their owner; judge the other four. A structure.py count of the same rule is a possible barrier (about 1 s).

### D14-s1-03 (low, bug, N-postreview-merge-red): Merging main into a branch turned 8 of 21 measurable heads red between 17 and 31 December

Of the 21 merges of main into a branch from 2026-12-17 to 2026-12-31 with check runs at both ends, 8 have a check that fails at the merge and did not fail at the reviewed parent, 7 on a check not also red on main.

The class mechanism in bugclasses.json: no local instrument grades the merged tree before it is published. 324 of the 345 merges in the window have no runs at one end, so 8 is a floor and no rate is claimed. The cause of each red was not established: nightly-ha and validate-hacs can fail for outside reasons.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/gh_rows.py` gives 8 merges
- Perturbation: --perturb: read each merge with its reviewed parent's failures, as if no merge had happened gives 0
- Property: A merge of main into a reviewed branch is graded before its head is published.
- Fix and barrier: Run the scoped gate and the ratchet checks on the merged tree before a recarry push. Seconds: that of the scoped gate, not measured here.

### D14-s1-04 (low, bug, new): app_comment.sh posts a verdict again at a head that already carries it

Given one verdict file twice at one head, app_comment.sh sends 2 comment POSTs and never reads the thread first.

bus.sh remembers posts in a local file and app_comment.sh reads nothing back before posting, so a second caller or machine repeats the comment. On GitHub 6 of 20 merged pull requests since 2026-12-30 carry a second merge verdict at the same head within 13 s; in the three such pairs read, the text is identical but for the bus: line the second lacks. A seventh pull request (5033) has two different review texts and is not counted. Which caller sends that second one was not found in the tree.

- Command: `bash dev/audit/rounds/round13/D14/s1/double_post.sh` gives 2 posts
- Perturbation: --perturb: refuse when the posted comment already opens with the same verdict line gives 1
- Property: One verdict at one head is one comment, whoever posts it.
- Fix and barrier: Read the thread in app_comment.sh before the POST and refuse a verdict line the app already posted; add a self-test arm (about 1 s).

## Non-findings

| claim | command | value |
|---|---|---|
| N-period-rollover: the last window or day enters its period in 9 tariff cells and the curve learner | PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/period_seams.py | rollover_lost=0; --perturb 9 |
| N-inverted-aggregate: billed peaks equal an independent k-largest mean in 8 cells | PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/period_seams.py | aggregate_wrong=0; --perturb 8 |
| N-partial-window-extrapolation: no month factor under 24 h of coverage in 14 cells | PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/period_seams.py | extrapolated=0; --perturb 8 |
| P8: every money surface follows the feed currency on a SEK instance with a EUR feed | PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/money_currency_control.py | money_seams=0; --perturb 12 (the committed detector's own --perturb is a no-op at this tree, as its header says) |
| P10: no model kernel runs on the loop for 8 user what-if asks, all answered | PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/loop_kernels.py | loop_kernels=0; --perturb 4074 |
| P10: the six replayed-day arms hold | PYTHONPATH=tests/hastub python3 tests/replay.py --kernel-checks base fallback sysid away learner whatif | 6 of 6 ok (run as two parts) |
| N-name-sort: 20 families contiguous in each of 6 languages | PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/copy_and_names.py | split=0; --perturb 1 |
| N-table-value: 27 unit and catalogue entries match an independent computation or apply; the catalogue prices themselves were not checked against the grid companies | PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/copy_and_names.py | table_wrong=0; --perturb 1 |
| N-future-clamp: future stamps in boost, ledger and accuracy survive the load bound; away has no bound by declaration | PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/state_seams.py | clamped=0; --perturb 8 |
| N-reap-lock: the stop reaps under a held solve lock within 2 s | PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/state_seams.py | reap_slow=0; --perturb 1 |
| N-event-misattribution: three charge-start dips book no draw and a real draw is booked | PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/state_seams.py | dip_booked=0, draw_booked=0.2255 kWh; --perturb 1.8153 |
| N-wrong-law: 9 physical effects have the right sign | PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/state_seams.py | law_wrong=0; --perturb 1. First take read 2: probe gap, the lift is priced only with cop_flow_carnot and the 1.0 floor binds at -20 degC |
| N-unbounded-retention: the two containers of listed or neighbouring instances stop growing over 4 years; other appended lists were bounded by reading only | PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/state_seams.py | grown=0; --perturb 2 |
| N-dead-input: 283 option keys; 7 had no consumer name, 4 are read by the form or entry_config, 3 move the model parameters | PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/static_seams.py ; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/dead_input_dyn.py | inert=0; --perturb 1 |
| N-entry-data-placement: no slot or options key belongs to entry.data | PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/static_seams.py | misplaced=0; --perturb 1 |
| N-entity-metadata: 62 sensor classes carry a unit and state class their device class allows, by a rule table written here because the real Home Assistant is not installed | PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/static_seams.py | meta_wrong=0; --perturb 1 |
| N-partial-payload-parse: all four price blocks are kept | PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/static_seams.py | dropped=0 of 96; --perturb 24 |
| N-unordered-tiebreak: 6 captured payloads are identical under 4 hash seeds; the capture holds no solved plan | PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/hash_ties.py | differing=0; --perturb 6 |
| N-stamp-claim-conflict: 4 branch shapes merge after a claim-deleting stamp, two releases are still refused | PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/claim_merge.py | refused=0; --perturb 4; --null 1 |
| N-objective-as-money: no seam | python3 tools/audit/classes/n_objective_as_money.py | seams=0; four plants each 1 |
| N-orphan-doc: every reader document is linked | python3 tools/audit/classes/n_orphan_doc.py | orphan_doc=0; --perturb 1 |
| N-instrument-locator: 581 locations printed by 27 class scripts exist and are not blank; whether each names the right symbol was not checked | PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/locators.py | bad_locations=0; --perturb 581 |
| N-gate-yield: no blocked verdict in the window 2026-12-30 to 2026-12-31 | PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/gh_rows.py | blocked=0 of 42 |
| N-approval-rebuy: no verdict bought again on an unchanged diff at a new head; the same-head repeats are D14-s1-04 | the N-approval-rebuy row of $HOME/d14-gh-inputs.json | unchanged_rebuy_total=0 over 20 pull requests |
| N-orphaned-handoff: one topic with a body, no pull request and no ancestry, r13-nzone-proto-p1-p3, 57 h old; whether a prototype owes a pull request was not established | PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/gh_rows.py | stranded=1 of 53 |
| known open D14-s1-84 still reproduces: run names the umbrella rewrites | PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/gh_rows.py | p2b_name_mismatch=22 |
| known open D14-s1-04 still reproduces: comment sentences over 40 words, whole repository | PYTHONPATH=tests/hastub python3 tests/comment_ratchet.py | long_units_head=1844 in 282 files, none gained |
| known open D14-s2-81 still reproduces: the N-staleness detector exits on an error | PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/locators.py | n_staleness.py rc=1 |
| Pre-fix re-finds: each metric is nonzero at the parent of its fix and zero at the baseline | PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/prefix_refind.py | 6 arms of 6 |

## Coverage

| step | universe | examined | redispatched examined | redispatched not reached |
|---|---|---|---|---|
| D14.M2 | 29 | 29 | 21 | C7, C16, C19, C25, C146, C149 |
| D14.M3 | 29 | 29 | 37 | C31, C32, C33, C34, C35, C36, C37, C38, C39, C40, C41, C42, C43, C44, C45, C52, C61, C64, C70, C81, C144, C147, C150 |
| D14.M4 | 29 | 29 | 37 | C87, C88, C89, C90, C91, C92, C93, C94, C95, C96, C97, C98, C99, C100, C101, C107, C112, C117, C123, C126, C132, C139, C140, C141, C142, C148, C151 |

A redispatched item is not reached where its class is now `barriered` or `detector`, which are D14-s2 cells, or where it mixes such classes with these.

## Unfinished

- Pre-fix re-finds were made for six classes. The others rest on one-line re-introductions: no single fixing commit was identified for them.
- Whether an ENTSO-E sensor publishes prices_today/time rows, which the parser reads as 0 rows: community.home-assistant.io is outside this box's network policy.

## Leads

- `custom_components/heatpump_optimizer/price_model.py` `entity_rows`: README names ENTSO-E sensors exposing raw_today; a prices_today list of time/price rows parses to 0 rows. Check the integration's real attributes.
- `custom_components/heatpump_optimizer/grid_fee.py` `SWEDEN_CATALOG`: The Ellevio row is labelled valid to 2026-05-31 and is still offered and applied at the baseline.

## Harnesses

- `dev/audit/rounds/round13/D14/s1/borrow.py`
- `dev/audit/rounds/round13/D14/s1/claim_merge.py`
- `dev/audit/rounds/round13/D14/s1/copy_and_names.py`
- `dev/audit/rounds/round13/D14/s1/dead_input_dyn.py`
- `dev/audit/rounds/round13/D14/s1/double_post.sh`
- `dev/audit/rounds/round13/D14/s1/gh_rows.py`
- `dev/audit/rounds/round13/D14/s1/gh_slice.json`
- `dev/audit/rounds/round13/D14/s1/hash_ties.py`
- `dev/audit/rounds/round13/D14/s1/hdr.py`
- `dev/audit/rounds/round13/D14/s1/locators.py`
- `dev/audit/rounds/round13/D14/s1/loop_kernels.py`
- `dev/audit/rounds/round13/D14/s1/money_currency_control.py`
- `dev/audit/rounds/round13/D14/s1/period_seams.py`
- `dev/audit/rounds/round13/D14/s1/prefix_refind.py`
- `dev/audit/rounds/round13/D14/s1/state_seams.py`
- `dev/audit/rounds/round13/D14/s1/static_seams.py`
- `dev/audit/rounds/round13/D14/s1/tools_path.py`

## Exposure

bugclasses.json with its instance lists; the subject lines of six fixing commits and five exported pre-fix trees (adcb782bd1, da9c3582a3, 05e00fb4ce, 1c4d70fdd, cad31dde12, 7b4ef782bc); $HOME/d14-gh-inputs.json; GitHub check runs of merges since 2026-12-17; eight verdict comments on pull requests 5021, 5024, 5028 and 5033. One helper searched file names and matching lines across all tracked files, which touched dev/audit/rounds and dev/programme; no report there was opened. One web search on ENTSO-E sensor attributes.
