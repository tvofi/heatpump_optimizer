R11-SEAM-docs (round 11, size L): reader docs carry each fact once and the number the code holds. Approved design: design/r11-seam-docs at 7a9d662e73c0 (design-verdict/r11-seam-docs: "Design review: approve 7a9d662e73c0afce8f1f48a2d110b13504132ad0"). Text-only for the product: no file under custom_components/ or www/ changes, so the D12 combination matrix has no row (design section 5: "D12 cells: none; no behaviour changes").

Issues #3746, #3778 and #3792 are this group's roster issues; the roster names none in its `fixes`, so this pull request references them and closes none (pr-contract's intended list).

What changes, finding by finding:

- D5-s2-01, one home per fact. README's options-page tables go; README keeps its count sentence (the one document `check_prose_tree_counts` reads for the editable-page shape) and links docs/configuration.md "Changing settings later", whose rows now carry the true union of the two drifted copies, each checked against the page's fields in translations/en.json (caution with guessed prices; edited before they are saved; comfort learning, identification, the price prior and a week of debug data; the controller response time). configuration.md's nine wizard rows that repeated an options-page row become pointers to that row. The setup-flow diagram lives only in README's Quick start; configuration.md and setup.md link it. The interval sequence diagram lives only in how-it-works.md "The planning cycle", which takes README's two facts it lacked (the objective's constraints: comfort floor, tank limits, legionella clock, fuse and peak caps); README links it, and its two renders, its mermaid_figures.json row, render_mermaid.mjs's name and its tests/closure.py and tests/closures.json entries go with it. The README-graphics arm's null control that planted on that figure is re-pointed at the setup-flow figure.
- D5-s2-02: docs/architecture.md's opening paragraph links docs/CONTRIBUTING.md. docs/ecl110.md stays the `MOVED_PAGES` stub.
- D5-s2-03: how-it-works.md "Active system identification" and README's Learning Model Status row state the identification loss's basis (the configured zone total, `sysid.SysIdResult.heat_loss_kw_per_c`).
- D5-s2-04/05/06: the generator comments in make_model_figures.py (it is in doc_claims.py's closure, an edit selects it), make_card_figures.mjs (FONT is the system stack make_model_figures.py's FONT also draws with) and make_card_weekly_figure.mjs, every sentence at or under 40 words.
- D5-s2-08 (D6-s1-01 merged in): how-it-works.md's input ages from `const.INPUT_MAX_AGE_MINUTES` and `INPUT_ON_CHANGE_MAX_AGE_MINUTES` (six hours for the report-on-change probes, 60 min for the valve outlet and wood tank).
- D5-s2-09: the start cost is the per-start term and the commit pass, pointing at "A priced start is counted as one start". D5-s2-10: hot water follows "The house has a hot water tank", the presence trio only on an entry without the switch (`thermal_model.dhw_enabled_from_config`). D5-s2-11: Quick setup is the last of the eight first-menu pages, above Advanced settings.
- D6-s7-01: docs/CONTRIBUTING.md to `tools/ci/prelude.py`, `tools/pr/codeql_scope.py`, `tools/pr/outside.py` and `checkPrBody`: a fork pull request is scoped like any other; the path table admits the pull request's own delivery row, puts CODEOWNERS-owned paths outside tests/ and docs/ in owner-read and the policy files (tests/README.md among them) in refused; `## Head` names the head commit.
- Barrier (class I5 is `barriered`): two arms in tests/doc_claims.py. `check_mechanism_defaults`: 61 pairs, `MECHANISM_DEFAULTS`, ported from dev/audit/rounds/round11/D5/s2/defaults.py to the names the tree holds and extended to the six input ages; a pair whose sentence no longer matches is a finding, never skipped. `check_one_home`: dup_paragraph, dup_fence and orphan_doc zero over README.md and docs/*.md, less the `MOVED_PAGES` stub (structure.py's rules). The R9-WEB-4 arm becomes "exactly one setup-flow diagram in the corpus, in README.md" (`setup_flow_home_is_readme`).
- Carry 2 (outside comment 6973525374 on #3299, credit Bankaifan): docs/heat-curve.md's *[third party]* mark becomes *[measured]* with the one install, firmware V3.92.3 and the five E/F points; T is the instantaneous outdoor temperature; *[measured]* joins the legend. The firmware is written V3.92.3, as the paragraph's first mention is, because a bare dotted triple is a history phrase to `check_stateless`.
- Carry 0, carry 1 and D6-s1-02 re-measure as nulls (`## Figures`); none of the three changes a sentence. Carry 2 is the heat-curve item above.
- Carry 4 (round-11 re-intake, judge batch 1, four D5-s1 findings, class I5): (1) D5-s1-01: the two-tank model runs on a throttling valve, two zones and either wood-tank probe (`ThermalParameters.two_tank_modelled`, `wood_tank_configured` reads top or bottom); docs/setup.md's Wood buffer tank row, docs/configuration.md's layout catalog and Wood tank top sensor row, and how-it-works.md's two-tank paragraph now say so. (2) D5-s1-02: README counts three kinds of control (the switch, the heat curve reached one of three ways, the compressor frequency) above its five-row table, in the four places that counted "three paths"; docs/index.html quotes the reworded sentence (`check_product_page`). (3) D5-s1-03: how-it-works.md sends the transfer fee to **Advanced settings → Transfer fees and contract** and the masks to **Grid peak tariff**; the same class's other informal page names (heating-system, metering, wood, building, sensors, expert, learning) become the menu labels, in README.md, docs/automations.md, docs/configuration.md and how-it-works.md, and dashboard-card.md's Hot water page is named in bold as the menu shows it. (4) D5-s1-04: a time-of-use rule above the bound is refused on save (`grid_fee.spec_problem`); a fee reaching the plan any other way is flagged by a repair issue (`_audit_grid_fee`).
- Carry 3 (items d28e5b31, from r11-docs-supported-installs): not built here, `## Forward-carry` says why. Carry: R11-SEAM-docs

Departures from the design, raised: docs/index.html, docs/automations.md and docs/dashboard-card.md are outside the roster's files; the latter two carry carry 4's page names, and docs/index.html quotes two sentences this diff rewords. docs/index.html first: Four of its `data-src` claims quoted README's interval diagram; with the diagram homed in how-it-works.md they point at `docs/how-it-works.md#the-planning-cycle`, and that diagram's three lines take README's wording so each quoted fragment is in the section (`check_product_page`: "every data-src claim is in its section of the reader documents"). Rejected: keeping README's diagram for the product page (the dup_fence the design removes).

Overlap with #4104 (R11-SEAM-product-text, open at this head; its head dd646e6ca2): it edits docs/configuration.md (heading case on the wizard screens, one sentence near the arbiter's hot-water charge), docs/setup.md (one image alt text) and tests/doc_claims.py (`_key_shapes`, `_absent_keys`). `git merge-tree --write-tree --name-only HEAD dd646e6ca284219374b08615dde742eb1282248c` merges every one of those files cleanly; its one conflict is custom_components/heatpump_optimizer/translations/de.json, which this diff does not touch. Both texts are kept: nothing here rewords a heading #4104 recases, and my anchors (`#comfort-and-temperatures`, `#hot-water`, `#hot-water-tank-and-inlet`, `#changing-settings-later`) are on options-page headings #4104 leaves alone. #4104 also edits the card source; its own card group re-takes the page figures it moves (`tests/card_browser.mjs` P40, run on its head), so carry 0 owes it nothing.

## Head

`6c9cae290fb088d0ce4db0439d64bdf59b12d9ed` merges origin/main `6ece58f66ebfe19fca2fc3d76ff3616821c59c79` (tip at 2026-12-10T09:26:58Z) into this PR's head `8c5d6e954213f4910b467aa8dfd9b31c2031905a` by hand, `--no-ff` with the claimnotes and ledgermerge drivers configured (conflict-resolution seat); the delta reviews from 8c5d6e95. Resolution per file:

- `docs/automations.md`: one content conflict, the last two lines of the blueprint list. Main (#4067) rewrote the Notifications line to name `saving_wood_cost`; this PR rewrote the wood-window line to name the **Heating system and heat storage** page. Each side changed only its own line, so the merged list takes main's Notifications line and this PR's wood-window line. Both checked against the merged tree: blueprints/automation/notifications.yaml branches on `data.saving_wood_cost == 'estimated'` then `data.saving_includes_wood` with the "price or the sensors that estimate it are missing" message, and `wood_lighting_lead_minutes` sits under the en.json options step titled "Heating system and heat storage". Main's monthly-receipt table row auto-merged unchanged.
- `tests/closures.json`: resolved by the ledgermerge driver (inert_reads merged as a set). The other files auto-merged.

Checks on the merged tree: `python3 tests/doc_claims.py`: ALL 470 checks PASSED. `python3 tests/structure.py`: STRUCTURE RATCHET PASSED; no budget re-recorded. `python3 tests/entities.py`: ALL 2940 ENTITY CHECKS PASSED. Scoped prepr (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh`, the owner's ruling): `PRE-PR: 6c9cae290fb088d0ce4db0439d64bdf59b12d9ed rc=0`. `python3 tests/mutation_table.py --pin-killed --base origin/main`: PIN KILLED: nothing to pin. Scope: `tests/closure.py select` prints MODE: FULL (this PR edits tests/closure.py), so CI runs every script; the scripts named here are the ones the brief names.

`8c5d6e954213f4910b467aa8dfd9b31c2031905a` merges main `12c3eaa` into the previous head: an automatic merge by the orchestrator, no resolution (its only reds are inherited from a merge base before #4209/#4210, which cure them on main). The reviewed code is unchanged.

`730c8dffcf9d581cef73700e76c9973d33cac376` merges the authored code head `b150c1cfb7cfe56b22403748a6fab3b6fdd2f5db` and then merges origin/main `84b68dc994` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`b150c1cfb7cfe56b22403748a6fab3b6fdd2f5db` merges origin/main `84b68dc994c068ca1a6516f5b3c12b2bb4f152ab` into this PR's head `e16d1d6c0badb0c2a4bf727a40efb5cc4ba6f146` by hand, `--no-ff` with the claimnotes and ledgermerge drivers configured (conflict-resolution seat); the delta reviews from e16d1d6c. Resolution per file:

- `docs/configuration.md`: one content conflict, in the note under the return-temperature row. Main renamed the label to *Floor or radiator loop return temperature sensor*, and this PR changed "on the sensors page" to "on the **Sensors and entities** page". The merged line keeps both: main's label and this PR's page name. No other line changed.
- `tests/closures.json`, `dev/audit/rounds/round4/D6/claims.md`, `dev/audit/rounds/round4/D6/claims.json`: resolved by the ledgermerge driver (closure sets merged; the D6 register merged by `tools/merge/d6_register.py`). `docs/setup.md`, `tests/closure.py`, `tests/doc_claims.py` and `tests/entities.py` auto-merged.

Checks on the merged tree: `python3 tests/doc_claims.py`: ALL 470 checks PASSED (the script that owns docs/configuration.md). `python3 tests/structure.py`: STRUCTURE RATCHET PASSED, so no row moved and no budget was re-recorded. `python3 tests/mutation_table.py --pin-killed --base origin/main`: PIN KILLED: nothing to pin (no production line changed). `python3 tests/comment_ratchet.py`: OK (long_units 2271 at base and head). Scoped prepr (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh`, the owner's ruling): `PRE-PR: b150c1cfb7cfe56b22403748a6fab3b6fdd2f5db rc=0`.

`e16d1d6c0badb0c2a4bf727a40efb5cc4ba6f146` merges the authored code head `f1d37e463925cb7cd8f3fa43289f8e9b9eb0ed77`.

`f1d37e463925cb7cd8f3fa43289f8e9b9eb0ed77` is the head, one commit over the PR head `68ba01adff79f90ee5321e525a67d4b4aefc8761` (review/4164's block, 8a9a5ba093): dev/audit/harnesses/r11_seam_docs/mutants.py's M5 anchor pair now names the production line `if len(_WORDS.findall(para)) >= 12:` (and its `>= 1200` mutant), which repair 3f623f8255 wrote when `one_home_findings` moved onto text_ledger.py's `_WORDS`; the old inline-regex anchor matched nothing, so the driver stopped at M5 and M6 to M9 never ran. That pair is the only change. `git merge-tree --write-tree origin/main HEAD` merges cleanly, so main is not merged in.

`68ba01adff79f90ee5321e525a67d4b4aefc8761` merges the authored code head `303f0ff2e0b0e17a49b8ea6bb2e3a93be192e11b` and then merges origin/main `bd8cfa6d12` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`303f0ff2e0b0e17a49b8ea6bb2e3a93be192e11b` merges origin/main `bd8cfa6d` (the v10.2.3 stamp) into this PR's head `c68579f9` by hand (conflict-resolution seat). `tests/doc_claims.py` held two conflicts, both sides appending at one place (a test section each, and one runner call each); both are kept whole, this PR's first, and every line each parent added against the merge base is present in the merged file, which compiles. The D6 register (`dev/audit/rounds/round4/D6/claims.md`, `claims.json`) is generated: its merge driver kept main's C108 count (106 links), so it was re-generated on the merged tree with `claims.py` and now reads 111 links (103 at the merge base, this PR's 5, main's 3), broken=[]; no other row moved. `tests/structure.py` on the merged tree: STRUCTURE RATCHET PASSED; no budget changed.

`c68579f9d58fae58f58d6051b2a3159cbe5cf747` merges the authored code head `e5019a0e591ac95e707bff82caa37081180ff60f`.

`c9c507091c79380b86b3773fc9b91385d15e7212` merges the authored code head `e5019a0e591ac95e707bff82caa37081180ff60f`.

`e5019a0e591ac95e707bff82caa37081180ff60f` is the head, two commits over the PR head `77a94fcac8b49b62de5897c08f16c182d602a15e`, merge base f119b8260f172ada43f46066512adedd7e5537af, measured 2026-12-06 UTC on this Linux x86_64 host; `git merge-tree --write-tree origin/main HEAD` (origin/main 0dca3ae40a) merges cleanly, so main is not merged in. The two commits repair the five reds CI run 47696498892 read as introduced at 77a94fca (`## Red checks`):

- 3f623f8255 one grammar per concept: tests/doc_claims.py's `one_home_findings` imports `BLOCK_START` and `WORDS` from tools/audit/text_ledger.py (already in its closure) instead of writing them a second time, and dev/audit/harnesses/r11_seam_docs/contributing_table.py reads delivery-row paths with tools/audit/seat/record_row.py's `ROW_PATH`; tests/entities.py reads the options-page labels at their one home, the table under docs/configuration.md "Changing settings later", and also requires README's link to it; dev/audit/rounds/round4/D6/claims.json and claims.md regenerated (C108: 103 -> 108 relative links, the links this diff adds, all resolving).
- e5019a0e59 tests/closures.json: `inert_reads` for tests/harness_headers.py gains the seven dev/audit/harnesses/r11_seam_docs/*.py files (`./tests/derive_closures.sh --single tests/harness_headers.py`, Linux).


## Mutation proof

Repair commit, tests/entities.py's re-homed label check: mutant `docs/configuration.md` with its *Grid peak tariff* row deleted (all else at this head) -> `1 of 2898 ENTITY CHECKS FAILED` (at 68ba01ad, after main's merge, review/4164 read `1 of 2899`, its null `ALL 2899`), that check, naming `Grid peak tariff`; unmutated at this head `ALL 2898 ENTITY CHECKS PASSED` (null control) (`PYTHONPATH=tests/hastub python3 tests/entities.py`). Fix reverted (the check reading README): it FAILS at this head on eight labels, which is the CI red itself.

Driver re-run at `f1d37e463925cb7cd8f3fa43289f8e9b9eb0ed77` from a clean worktree at that head (M0 to M9 all run, the worktree clean afterwards; at `68ba01ad` it stopped with AssertionError at M5, the old anchor). No added line is outside tests/ and dev/, so prepr's MUTANT_CMD draws none; every comparison line of the two new arms and the rewritten R9-WEB-4 predicate is mutated by hand, in place and restored, by `python3 dev/audit/harnesses/r11_seam_docs/mutants.py` (it runs `check_mechanism_defaults`, `check_one_home` and `check_product_page` per mutant). M0 is the null mutant (a comment edit):

- M0 null (comment edit): exit 0, nothing red
- M1 `len(locs) > 1` to `> 2` (dup_paragraph): KILLED by "null control: a setup.md paragraph repeated in README is a dup_paragraph finding"
- M2 `>= 0.6` to `>= 1.1` (dup_fence share): KILLED by "null control: how-it-works.md's sequence diagram copied into README is a dup_fence finding"
- M3 `not links` to `links` (orphan_doc): KILLED by "no paragraph, fenced block or document breaks the one-home rule" (orphan_doc: docs/CONTRIBUTING.md ...)
- M4 the `MOVED_PAGES` exemption dropped: KILLED by the same check (orphan_doc: docs/ecl110.md)
- M5 the paragraph floor `>= 12` words to `>= 1200`: KILLED by the dup_paragraph null control
- M6 `abs(stated - have) > 1e-9` to `> 1e9`: KILLED by "null control: the four report-on-change probe ages planted back to one hour are four mismatches"
- M7 an unmatched pair skipped instead of reported: KILLED by "null control: the four report-on-change probe ages reworded are four unmatched pairs, not four skipped ones"
- M8 `setup_flow_homes(corpus) == ["README.md"]` to `"README.md" in setup_flow_homes(corpus)`: KILLED by "null control: a copy planted in docs/setup.md is a second home, refused" (a first cut kept the predicate inline beside a null control that called only the helper, and M8 survived; the predicate is now one function both checks call)
- M9 the setup-flow selector matching nothing: KILLED by "exactly one setup-flow diagram in the corpus, in README.md" ([]) and its null control

With the fix reverted (head tests/doc_claims.py over the merge base's documents, arms above only): 6 of 24 checks FAILED, "each of the 61 pairs is read from the text and states the production value" (52 read; the setup legionella row and the six age pairs unmatched), both age null controls, "no paragraph, fenced block or document breaks the one-home rule" (dup_paragraph README.md:988 docs/configuration.md:346 first), "exactly one setup-flow diagram in the corpus, in README.md" (['README.md', 'configuration.md', 'setup.md']) and its null control.

## Unpinned sites

n/a: the diff adds no line outside tests/ and dev/ for the mutation lane to draw; the hand mutants above cover every comparison line the two arms and the R9-WEB-4 predicate add.

## Null control

- Every claim file is byte-identical to the merge base (`git diff --quiet dc1c8966a79a1a915bdbe41865d5bc21fbf89aae HEAD -- tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt`), and no golden fixture or production file is in the diff.
- Each harness whose metric reads the code, not the sentence, reads flat at both ends, and its companion reads the sentence (`## Figures`): defaults (code pairs), comments.py false_units, menu_order.py, cycling.py, dhw_enable.py, contributing.py's ci arm.
- Carry 1, D6-s1-02 and carry 0 re-measure as nulls, each with the perturbation that turns it (`## Figures`).
- The card page figures: no file under docs/img/card/ changes; tests/card_browser.mjs's `HPO_PAGES_OUT` render at this head matches docs/img/card/pages.json (size and structure) for every page.

## Figures

At `13986a60afa9e9ccea6ca578a1b49014f8b0b1f5` against the merge base dc1c8966a79a1a915bdbe41865d5bc21fbf89aae (a detached worktree), PYTHONPATH=tests/hastub, run from each checkout's root; the round's harnesses are the tree's own under dev/audit/rounds/round11/, and five that stop on a renamed symbol run through `dev/audit/harnesses/r11_seam_docs/ports.py <name>`, which applies the literal replacement its docstring names to a temporary copy and refuses if it no longer matches:

- D5-s2-01 `python3 dev/audit/rounds/round11/D5/s2/structure.py`: dup_paragraph 15 -> 0, menu_twin_drift 15 -> 0, dup_fence 4 -> 0, orphan_doc 2 -> 1 (docs/ecl110.md, the `MOVED_PAGES` stub), link_anchor_missing 0 -> 0, link_file_missing 0 -> 0
- D5-s2-02 the same run: orphan_doc docs/CONTRIBUTING.md at base, absent at head
- D5-s2-03 `python3 dev/audit/rounds/round11/D5/s2/basis.py`: basis_stated 0 -> 2 (basis_gap_pct 18.9 at both ends, a code figure); null `--ratio 1.0`: basis_gap_pct 0.0
- D5-s2-04/05/06 `python3 dev/audit/rounds/round11/D5/s2/comments.py`: long_sentences 8 -> 0 (5 + 2 + 1 at base); false_units 2 -> 2, unmapped 0 -> 15 units: it judges the facts the two units name, and the rewritten units no longer key to its rows. Companion `python3 -I dev/audit/harnesses/r11_seam_docs/comment_texts.py`, each unit's text against its fact: false_comment_texts 2 -> 0 (docstring_says_nothing_reads_it 1 -> 0 against fact_in_doc_claims_closure 1; font_comment_says_readme_hero 1 -> 0 against fact_readme_hero_has_font_stack 0)
- D5-s2-08 `python3 dev/audit/harnesses/r11_seam_docs/ports.py defaults` (the round's harness, TANK_RISE_C read from duty_ledger): base mismatches 2 (BAD docs/how-it-works.md:1045 indoor and tank max age: doc 60 vs 360) of 56 pairs; head mismatches 0 of 51, its six age regexes unmatched by the rewritten sentence, which `check_mechanism_defaults` reads: 61 pairs, 0 findings; its null (the four probe ages planted at one hour) 4 mismatches
- D5-s2-09 `python3 dev/audit/harnesses/r11_seam_docs/ports.py cycling`: doc_smooth_units 1 -> 0; swing_minus_flat 0.000 at both ends (the shipped term counts starts), null `--null` 22.000
- D5-s2-10 `python3 dev/audit/harnesses/r11_seam_docs/ports.py dhw_enable`: doc_presence_units 1 -> 0; contradicted 7 of 7 at both ends (the resolver's switch wins), null `--null` 0
- D5-s2-11 `python3 dev/audit/rounds/round11/D5/s2/menu_order.py`: quick_setup_from_end 2, last_entry advanced at both ends (the menu); the sentence is the sibling grep's
- sibling sites, design section 5's rule `grep -n -i 'step-to-step\|prices swings\|smooth term\|activates as soon as\|last entry\|nothing is skipped' README.md docs/*.md`: 5 lines at base (CONTRIBUTING.md:55, how-it-works.md:309, :859, :875, setup.md:140), 0 at head; each is a finding above, closed here
- D6-s7-01 `python3 dev/audit/harnesses/r11_seam_docs/ports.py contributing --repo <a git dir holding the merge base>`: false_rows 4 -> 0 (unmapped 11 -> 17: rewritten units leave its rows); ci_skipped_switches 21 at both ends (what a fork pull request skips: the sentence changed, the code did not), ci_null_push 0. Companion `python3 -I dev/audit/harnesses/r11_seam_docs/contributing_table.py .`, the page's table read literally in the form the page holds, against `outside.Rules.classify` over `git ls-files`: class_mismatch 2135 -> 0 files (2130 delivery rows, 4 CODEOWNERS-owned dev/audit/ paths, tests/README.md at base); ci_sentence_nothing_skipped 1 -> 0; head_rule_stated 0 -> 1
- D6-s1-02 `python3 dev/audit/harnesses/r11_seam_docs/ports.py claims` (stale anchors skipped): legionella_default true (7 days) and learner_converges_35pct true (scale 1.000 -> 1.331, breach 10.39 -> 0.26 K·h) at both ends: the null holds, no sentence changes. Its false_claims 2 (options_pages, echo_grace_60s) at both ends are the harness's own stale expectations (24 pages, 60 s) on anchors the docs no longer carry; it writes no row for either
- carry 1 `python3 -I dev/audit/harnesses/r11_seam_docs/carry1_valve_target.py`: `modbus_prefill._plant`'s mixing-valve write target over water control x two-zone against docs/configuration.md's pre-fill row: carry1_mismatches 0 at both ends; null (the row's two-zone condition dropped in memory) 1
- carry 2 the formula at E/F 30/22: `python3 -c "E,F=30,22; print([round(F+(E-20)*(F-T)/(20-(T-F)/2),2) for T in (8.25,6.5)])"` prints [27.12, 27.59]
- carry 0 `PYTHONPATH=tests/hastub python3 tests/plan_view.py && HPO_PAGES_OUT=<dir> node tests/card_browser.mjs` (ALL BROWSER CHECKS PASSED; the card source is the merge base's): 14 of the 16 PNGs under docs/img/card/ differ in bytes from the committed ones, pages.json unchanged. `python3 -I dev/audit/harnesses/r11_seam_docs/png_content.py <committed> <render>` (pixels differing by more than 48 levels): advisor-light 0 of 756096, savings-light 0 of 154176, setup-light 0 of 737088; null, advisor-light against advisor-dark: 745634. The committed figures already show the current advisor text (the old basis line and fuse step the carry names are not in them), so no re-take is committed: it would replace one host's raster with another's and change no content
- carry 4 `python3 -I dev/audit/harnesses/r11_seam_docs/d5s1_texts.py` (each stale sentence counted only while the code fact that makes it stale holds; the facts print 1 at both ends): two_tank_stale 4 -> 0 of 4, paths_three_counts 5 -> 0 (paths_table_rows 5), pages_unknown_names 13 -> 0 (the informal-name rule its docstring states, over README.md and docs/*.md), fee_stale 1 -> 0
- carry 4, the round's own harnesses `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D5/s1/<name>.py`: page_names missing_pages 1 -> 0 (null `--perturb` 0); two_tank_gate setup_md_mismatch 3 and configuration_md_mismatch 1 at both ends and fee_refusal refused_rules 3 at both ends, flat because each encodes the documents' old rule by hand or reads the code alone (the companion above reads the sentences); control_paths stops at both ends on the Known-limitations anchor main renamed (55b537cf5f fixed that half), and the companion's paths line reads its open half
- tests/doc_claims.py `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: ALL 457 checks PASSED (449 at the merge base; the merge base's own doc_claims.py over the merge base's tree: ALL 449 checks PASSED)
- structure `python3 tests/structure.py`: STRUCTURE RATCHET PASSED
- Architecture score `python3 tools/audit/archscore/score.py --diff dc1c8966a79a1a915bdbe41865d5bc21fbf89aae`: `Architecture score: dS +0.0000 NULL`
- scope `python3 tests/closure.py select --diff dc1c8966a79a1a915bdbe41865d5bc21fbf89aae`: `MODE: FULL -- every test script runs, nothing is scoped out.` (reason: tests/closure.py changes the gate itself). The edit drops the two deleted interval renders from doc_claims.py's recorded-closure list; leaving them would name files the tree no longer holds. The full suite is CI's to run; locally tests/doc_claims.py, tests/structure.py and `python3 tools/pr/ci_predict.py` (no closures, fast, governance or instrument red predicted) ran
- `python3 tools/audit/seat/tmp_paths.py --check`: 0 refused

## Architecture score

`Architecture score: dS +0.0000 NULL` (`python3 tools/audit/archscore/score.py --diff dc1c8966a79a1a915bdbe41865d5bc21fbf89aae`): no production module changes.

## Red checks

- `tests / nightly-status`: main's known red (#4183), inherited; this merge does not touch it.

Every red on run 47696498892 was introduced by this branch at 77a94fca and is repaired at its root; none is inherited: each failing line names a file or a sentence only this diff adds or changes (the duplicated regexes, the seven harnesses and the moved table are absent at the merge base), and main's newest run of the workflow (47705728355) concluded cancelled, so it gives no comparison. Each had a cheaper detector than CI, named here; the cause and process state are the root-cause seat's (defect-root-cause.md), not asserted by this fixer.

- `governance / wave-script`: AGREEMENT REFUSED, three unregistered grammars (doc_claims.py and contributing_table.py rewrote text_ledger.py's and record_row.py's regexes). Repaired by importing them. Cheaper detector: `node tools/policy/agreement.mjs --py-json` after `agreement_py.py`, about 12 s locally; at this head `RESULT divergent=0 unregistered=0 dead=0 refused=0`, `AGREEMENT ok`.
- `governance / instrument-self-tests`: `ci_predict self-test: 5 failed`, the five grammar-registration probes, whose output carried the three live unregistered grammars beside the planted one. Same root; at this head `python3 -I tools/pr/ci_predict.py --self-test` prints `ci_predict self-test: 0 failed`. The FIXTURE VACUOUS lines in that log are PIN output of passing self-tests, not failures.
- `tests / fast (3.14, 2/4)`: tests/entities.py "the README names every options page by its real menu label" read README for the table this diff gave one home in docs/configuration.md. Repaired by reading the labels in that table and requiring README's link to it. Cheaper detector: the scoped gate over tests/entities.py. The `closures-autofix: left out 1 failed recording ... tests/frontend.py` line is the autofix's note, not a check; tests/frontend.py passed in shard 3/4.
- `tests / fast (3.14, 3/4)`: tests/harness_headers.py, the D6 register left dirty (C108's link count). Repaired by committing the regenerated output. Cheaper detector: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` then `git status -- dev/audit/rounds/round4/D6`.
- `tests / closures`: INERT READS UNDER-APPROXIMATED for tests/harness_headers.py, the seven new harnesses. Repaired by `derive_closures.sh --single tests/harness_headers.py`; it adds exactly those seven paths. Cheaper detector: that same single re-derive, run when a harness is added.

## Forward-carry

- Carry 3 (items d28e5b31): the supported-installs matrix's `--markdown` regeneration and its `planned:` marks cannot run at this head: the generator is #4132's (R11-DOCS-SUPPORTED-INSTALLS, open, not on main), and the marks name eight D12 groups whose merges the carry waits on. Re-measure: once #4132 is on main, its registry's `planned` marks against `git log --merges origin/main` for each named group. It stays where it is, carry 3 of this group in dev/programme/rosters/wave-r11-groups.json on handoff/audit-r11-roster, pending the orchestrator's ruling on which seat runs the round-end docs pass. Carry: R11-SEAM-docs

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none





