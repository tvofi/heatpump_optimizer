head=4f5c0c973a39fcc04f1cbf6d8d75ca4b5acfb2c7
target=4f5c0c973a39fcc04f1cbf6d8d75ca4b5acfb2c7
main=13ff565ec038a724f60cce53b01092b03ed9f7e2
merged-tree=fa4b9f3781ac5b86ffcba2c6cc323d459e6c5052
run.sh rc=1 MODE: SCOPED -- 35 script(s) run, 6 scoped out.
selftests rc=0 46 selected by selftest_scope select, all OK (driver ran the job's steps untraced in a clean clone)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

Only failure: tests/entities.py, 4 of 3073 checks, all one cause: the tests/features.py freeze.
  tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records.
  Inherited from main, not this PR: the merge was a no-op (already up to date with origin/main 13ff565e);
  the PR diff touches neither tests/features.py nor the manifest, and origin/main's own features.py is 106245 lines with manifest 106244.
  (Needs the owner/orchestrator: main is red on this check; a raise of the manifest is a budget raise.)

owed-reds (print only):
arch-score / arch-score
budget-raise-gate / budget-raise-gate
codeql / Analyze (actions)
codeql / Analyze (javascript-typescript)
codeql / Analyze (python)
gate
governance / env-matrix
governance / policy-docs
governance / wave-script
hassfest / hassfest
pr-contract / pr-contract
tests / arch-instrument
tests / briefs
tests / browser
tests / closure-scope
tests / closures
tests / coverage
tests / coverage-ratchet
tests / fast (3.14)
tests / mutation
tests / typing
validate / validate-hacs

--- run.sh failing script tail (entities.py), last 60 lines ---
  ok   R10 N-no-expiry barrier: every 'entry covering now' lookup goes through plan_step.covering_index or is on the reasoned list with its exact count
  ok   R10 N-log-flood barrier: every unlatched WARNING/ERROR is on the reasoned list with its exact count -- a persisting condition goes through log_held
  ok   R11 N-log-flood barrier reach: every package logger is a module-level ``_LOGGER = logging.getLogger(...)``, the one name the barrier reads
  ok   the record job's three modes are all found, so the wiring check below reads something
  ok   every record-job invocation of --record, --stats and --sunset passes the same --window-cache file
  ok   Nightly's enumerate step is bracketed by its own M0 pair, the after reading under always()
  ok   the record job's push arm reads --record alone: --stats, --sunset and the filer wait on the window step's report
  ok   the window step reports on the schedule, a dispatch and the stamp, never an ordinary push
  ok   record_burst_replay counts demand as record + enumerate + rest, never the record job alone
  ok   every InputReader key is an options-flow entity field, so the Health card has its label
  ok   the machinery ratchet reads every key of the tracked machinery_budgets.json, and refuses a key it does not read
  ok   R10-CLONE-2238 P6: the accuracy, contract-comparison and frequency-advisor sensors all publish _evidence_attributes
  ok   the standing seats' shared terms are written once in standing.md, cited by each standing contract, and fixer.md carries the BOOTSTRAP remedy and decision 0013
  ok   `policy_lint.mjs --budgets` prints a moved policy file at its live path, naming the old-path key its caps sit under; an unmoved file names no key

-- The case runner and recorder (R11-CI-CASE-SELECT)
  ok   the case runner's self-test passes: spans match the R.section count, a span-wise run equals the script's own output, the recorder sees reads no code runs and moves no store shows, and the table merges per span
  ok   run.sh runs features.py and entities.py through the sampled span runner only on a pull request under a scoped gate; a push, a full scope, the nightly, a dispatch, the merge queue and a local run run each script whole (#3885)
  ok   run.sh's sampled route keys the lease and the shard on the script, never tests/case_select.py, and a run line with a third argument runs the script whole (#3885)
  ok   a light fork point resolves through its light ancestors to the heavy commit, nearest first (#3885)
  ok   a heavy fork point resolves to itself alone, and the walk stops at its limit (#3885 null control)
  ok   a checkout whose closure for env_drift differs from the fork point's never walks (#3885)
  ok   the lookup takes the entry the heavy push warmed, under the key that push wrote; the fork point alone misses and keeps its own key (#3885)
  ok   the default rule is tests/closure.py's selection: a file outside the capture's closure does not reach it, one inside does (#3885)
  ok   the walk stops at the first ancestor that reaches and never steps past it to one whose diff reverts the change (#3885 M6)
  ok   --cache-keys prints the light fork point's key, then its light ancestor's and the heavy push's, nearest first; --cache-key and a heavy ref print one (#3885 M8)
  ok   the run's lookup (main()) hits the heavy push's entry from a light fork point and reports the inputs it was written under; an empty cache keeps the fork point's (#3885 M7, M9)
  ok   a change to tests/closures.json is measured against the older commit's closures: equal ones do not reach the capture, a moved env_drift entry does (#3885 M10)
  ok   under tests/closure.py's rule a tree-identical ancestor continues the walk, it does not end it (#3885 M15)
  ok   main()'s run from a light fork point hits the heavy push's entry, ref -> heavy commit; an empty cache misses under the fork point's key (#3885 M11)

-- The per-span table is INERT (R11-CI-CASE-SELECT-P3)
  ok   a diff touching only tests/case_closures.json scopes to no script (the table is INERT, no gate file), while the same diff with tests/case_select.py runs every script

-- The tests/features.py freeze (R11-OWNER-FEATURES-SPLIT)
  FAIL tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home  [lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate]
  ok   the freeze manifest is its recorder's shape: an integer `lines`, a `seam_pins` map of span-id lists, and unique span ids covering every span case_select.split yields from tests/features.py
  ok   null control (span ids): a section appended, inserted mid-file, or repeating an existing title is refused by name; the live text under the same manifest is not
  ok   null control (lines): one line added inside an existing span is refused on `lines` alone; one line removed passes, so the freeze never refuses a move down
  FAIL null control (seam home): a dhw span in features_model.py is refused naming features_dhw.py; in features_dhw.py, or pinned in seam_pins, it passes; a seam header importing features.py and a script named for no seam are refused  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', "seam: tests/features_model.py holds span 'planted dhw span',
  FAIL null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', 'copy: tests/features_plan.py:4550 binds 
  ok   null control (copy, the resolution rule): a same-text def is a copy when the global it reads is imported from tests/plants.py, imported as tests/features.py imports it, either under another alias, copied beside it or bound nowhere; it is the script's own when that global is bound differently, by an assignment under another name included, or the def's text differs
  FAIL null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with every global it reads imported under another alias is refused by name; reading a name the script binds by assignment instead, it is the script's own  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', 'copy: tests/features_plan.py:4555 binds _
  ok   null control (copy, the import forms): over 32 pairs of a frozen-file and a seam spelling of one module attribute or another, a same-text def is a copy exactly when both resolve to one origin; a relative import matches at its own level only, a parameter shadowing the import is the def's own name, and a name a file also assigns is compared as written
  ok   null control (copy, the scopes): over 34 constructs binding the import's name in a nested scope and 10 nested parts read from the enclosing scope, a def reading the import at its own level is a copy aliased to the frozen file's origin, as written and with the alias name shadowed inside, and the script's own aliased to another; a top-level assignment's comprehension shadow is a copy, and an outer read of a helper written differently stays the script's own when an inner scope shadows it
  ok   null control (copy, a class body's order): over 17 class-body reads of a name the class binds, a read the module answers is a copy aliased and as written, one the class or an unknown order answers is a copy as written only, and every one aliased to another origin is the script's own; an unknown read of an import from another origin must resolve, and a read of the class's own def need not
  ok   census (a class body's order against CPython): 7918 class-body reads of X over generated bodies (21 binding forms, 18 read positions), every read the guard decides is the one CPython made, each form is decided as the order rule states, and the guard decides reads both ways
  ok   null control (copy, the tree read): a seam script's copy of a binding only tests/plants.py holds is refused once that file is in the tree, and not before
  ok   null control (laundering): the manifest has its own budget-raise-gate SCHEMA entry, `lines` a cap and `spans` and every `seam_pins` list frozen, so a span appended and the manifest re-recorded in the same diff is a raise on both, a new pin and a dropped span id are raises, `lines` re-recorded down is routine, and an unchanged manifest is none
  ok   mutpin: the solver status, next and last optimisation sensors publish the payload's own value
  ok   mutpin: the solar irradiance sensor merges the published solar diagnostics into its attributes, and an empty block adds nothing
  ok   mutpin: predictive insight reads normal on exactly 0.8 solar reduction and exactly 0.5 urgency, solar_anticipation below 0.8 and pre_heating above 0.5
  ok   mutpin: both plan sensors read 'no plan' before the first refresh (data None), 'heating now' on an active plan, and the slot count on an inactive one
  ok   mutpin: the contract comparison sensor without a configured comparison waits for its configuration, not for a settled month
  ok   mutpin: the plan narrative reads no state from items that are not a list, skips an item that is not a mapping, and reads idle on an all-idle list
  ok   mutpin: a waits-for-evidence subclass with no _waiting_for raises NotImplementedError on available, and every in-tree subclass overrides it

4 of 3073 ENTITY CHECKS FAILED
>>> FAILED: python3 tests/entities.py

