# D5-s10, audit round 12

Baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce`. Scope: the eight changed files of this seat's cells.

## Method

`text_ledger.py outline` prints no document, heading or link for these files, so D5.M1 to D5.M3 have an empty universe. `units --dim D5` prints 1931 comment and docstring units for D5.M4. `battery.py` runs path, symbol, flag, sentence-length and restatement checks on every unit. Delegated readers read all eight files against their code; each candidate they raised was kept only when a harness contradicted it by running or reading the production symbol. `ledger.py` writes one row per unit.

## Coverage

| step | universe | examined | not reached |
|---|---|---|---|
| D5.M1 | 0 | 0 | 0 |
| D5.M2 | 0 | 0 | 0 |
| D5.M3 | 0 | 0 | 0 |
| D5.M4 | 1931 | 570 | 1361 |

The 1361 units not reached carry a statement that was read and mechanically checked but not executed. `LEDGER.tsv` names each.

## Findings

### D5-s10-01 (low, hygiene): policy_lint.mjs: 14 comment statements the code or tree contradicts, and usage lines that cannot start

Fourteen statements in policy_lint.mjs's comments are contradicted by the value its own code or the tree yields (criterion C1), and 11 of the 12 usage lines in its header name a path node cannot load (C2). Lists, counts and the file's own location changed and the comments did not. Counts: 3 regexes against 6, 11 block classes against 28, 1 exclusion against 5, 3 extensionless files against 8, 5 rule copies against 10. Behaviour: a failed fetch does overwrite the window cache, a commit SHA is interpolated into a URL, the licence arm reads the commits file, the scan keeps any extension it does not list. Locations: the `red` step is in pr-contract.yml, fixer.md names no token file, CLAUDE.md does not carry the quoted sentence. usage_banner.py: 11 of 12 usage lines dead, and the header's six and three check classes are 15 and 4 in --list. battery.py: 12 mentions in 10 units of a path that moved.

- Number: 14 statements, `PYTHONPATH=tests/hastub node dev/audit/rounds/round12/D5/s10/lint_claims.mjs`
- Perturbation: In memory, cut RECORD_CLASS_RES, VERDICT_CLASSES and POLICY_DIR_EXCLUDE to the stated lengths and write the cache only on a complete fetch; observed 9
- Fix scope: Correct or drop the 14 statements, the header's usage paths and two class counts, and the 12 moved paths; prefer no count where the list is in view

### D5-s10-02 (low, hygiene): replan.py states a six-slot, five-group, one-network-path model; the code runs 20, 3 and two paths

Five statements in replan.py's comments and module docstring are contradicted by cli_caps and main at the baseline (criterion C1). The default caps moved to 20 slots, 20 seats and a stamp every 3 production fixes; the module docstring, the stamp-cadence comment and check_plan's comment still say six, eight and five. --measure-sizes reaches size_durations.run, which calls gh, so --measure-ci is not the one network path.

- Number: 5 statements in replan.py, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s10/claims.py`
- Perturbation: In memory, DEFAULT_CAPS reads slots 6, seats 8, stamp_every 5; observed 1
- Fix scope: Name DEFAULT_CAPS in the docstring and comments instead of its numbers; name both network paths

### D5-s10-03 (low, hygiene): ci_predict.py's docstring miscounts its arms, says it runs no test, and misstates which red sets rc

Four statements in ci_predict.py's docstring and JOB comment are contradicted by its own arms, is_red and gate.REQUIRED (criterion C1). `Two more run CI's own command` introduces four arms. `Nothing here runs a test` but for AGREEMENT and four opt-in arms leaves out the default `mutants` arm, which starts up to four --self-test runs. A NO NULL CONTROL line of `mutation` sets rc 1 although the text excepts every mutation red. gate.REQUIRED also lacks the instrument job, not `ledger` alone.

- Number: 4 statements in ci_predict.py, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s10/claims.py`
- Perturbation: In memory, is_red calls no mutation line red and REQUIRED gains the instrument job; observed 2
- Fix scope: Rewrite the arms paragraph from ARMS and GATED_ARMS, name the null-control exception, and list instrument beside ledger

### D5-s10-04 (low, hygiene): web-fix-wave.js names the wrong check as refusing a missing stage word

The STAGE_ALIASES comment says check-wave-script.mjs refuses a registered stage word missing from the script; for 13 of the 18 registered words it passes (criterion C1). The registry comparison lives in roster_lib.py's self-test, which refuses all 18; check-wave-script.mjs drives only a few words' behaviour and says so in its own comment.

- Number: 13 registered words, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s10/stages.py`
- Perturbation: Give check-wave-script.mjs the registry comparison the comment describes, in a temp copy; observed 0
- Fix scope: Name tools/audit/seat/roster_lib.py's self-test in the comment

### D5-s10-05 (low, hygiene): guard_pins.py cites seven topology.py lines that hold other code, and a planner statement that is absent

Seven line citations into topology.py point at lines that hold none of the code they quote, and one docstring attributes to dhw_planner.py a statement it does not make (criteria C1, C2). topology.py grew by about 420 lines above the cited code, so line 766 is now 1191 and 1037 is now 1484; the pins themselves still pass. `_mpo_dhw_floor_level` says dhw_planner.py calls the 0.1 kW floor an infeasibility; the word does not occur there.

- Number: 8 statements in guard_pins.py, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s10/claims.py`
- Perturbation: In memory, look each citation up at the line that now holds the quoted code; observed 1
- Fix scope: Drop the line numbers, keeping the function and the quoted condition; reword the planner attribution

### D5-s10-06 (low, hygiene): gate_lock.py says an out-of-range priority reads as 0; above the range it reads as the maximum

_read_priority's docstring says it returns 0 for anything outside 0..PRIORITY_MAX, and _read_priority('9') returns 2 (criterion C1). The return clamps with max and min, so an integer above the range becomes PRIORITY_MAX, the owner's top band, and only a negative or unparseable value becomes 0. The docstring's second sentence describes the clamp; its first contradicts it.

- Number: 1 statement in gate_lock.py, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s10/claims.py`
- Perturbation: In memory, _read_priority returns 0 for a value above the range; observed 0
- Fix scope: Say that an integer is clamped into the range and anything else reads as 0

### D5-s10-07 (low, hygiene): golden.py's strict-mode comment gives a scenario total and a moving fixture that no longer hold

The comment justifying the drift default says strict reports 34 of 55 changed with config_flow among them; there are 57 scenarios and config_flow passes strict (criterion C1). The figures were recorded once and the matrix grew. The full strict run on this machine printed 56 of 57 changed, config_flow the one that held.

- Number: 2 statements, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s10/golden_claims.py`
- Perturbation: In memory, two scenarios fewer and a config-flow capture that differs from the fixture; observed 0
- Fix scope: State that strict comparison moves most fixtures on another machine, without the total or the config_flow example

### D5-s10-08 (low, hygiene): 240 comment and docstring units in the eight files hold a sentence over 40 words

335 sentences in 240 of the 1931 units exceed the 40-word bound of criterion C5; the longest is 133 words, in ci_predict.py's module docstring. Paragraph-long sentences accumulate clauses with each change. 153 of the 240 units are in policy_lint.mjs. A blank line, a list item or an aligned row ends a sentence in this count, so a list is not read as one sentence.

- Number: 240 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s10/battery.py`
- Perturbation: Add one sentence over 40 words to the first unit of each file, in memory: sentences 335 to 343, units 240 to 243; observed 243
- Fix scope: Split the long sentences where a file is next edited, the module docstrings of ci_predict.py and replan.py and policy_lint.mjs first

## Non-findings

- Every call, dotted name and flag the 1931 units name occurs elsewhere in the tree: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s10/battery.py` gave C2_symbol=0, C2_flag=0
- No unit restates its next statement word for word, two section banners and a regex fragment aside: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s10/battery.py` gave C3=3, all three artefacts of the extractor
- Paths m5_sysid.py, codeowners_gap.py and two pins run.sh absent from the export are tracked at the baseline under dev/audit/rounds/; the export strips them (harness gap): `git ls-tree -r --name-only 3b7bae2f984dbdc4b29666e326816db30af4c2ce` gave 4 of 4 tracked
- guard_pins.py's checks hold: `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` gave ALL 614 GUARD PIN CHECKS PASSED, rc 0
- check-wave-script.mjs passes at the baseline, so its old-path reads resolve through the move map: `node tools/policy/check-wave-script.mjs` gave 310 passed, 0 failed
- replan.py's self-test holds: `python3 tools/plan/replan.py --self-test` gave self-test: 0 failed
- ci_predict.py's self-test holds: `python3 tools/pr/ci_predict.py --self-test` gave ci_predict self-test: 0 failed
- golden.py's `defaulting to the fork point` note is true: env_drift.py resolves the ref to a merge base: `grep -n 'def fork_point' tests/env_drift.py` gave 1 definition, the merge base of HEAD and the ref

## Harnesses

- `dev/audit/rounds/round12/D5/s10/battery.py`
- `dev/audit/rounds/round12/D5/s10/claims.py`
- `dev/audit/rounds/round12/D5/s10/golden_claims.py`
- `dev/audit/rounds/round12/D5/s10/ledger.py`
- `dev/audit/rounds/round12/D5/s10/lint_claims.mjs`
- `dev/audit/rounds/round12/D5/s10/stages.py`
- `dev/audit/rounds/round12/D5/s10/usage_banner.py`

Each `.out` file is that harness's output at the baseline; `check.out` is `text_ledger.py check --plant` over `LEDGER.tsv`.

## Unfinished

- D5.M4: C1: 1361 units whose prose statement was read and checked for paths, symbols, flags and length but not executed; LEDGER.tsv rows them unverifiable. Largest: policy_lint.mjs, guard_pins.py, replan.py.
- D5.M4: C3 ran as a word-overlap check only and C4 (history over half) was not measured for any unit. Issue numbers were not resolved, as the seat reads no GitHub.
- D5.M4: Redispatched C4-C100, C102-C200, C203, C204, C206, C207, C209 and C211 name files outside this round's eight and were not run; C101 is part done (2 units contradicted, 5 pragmas or labels, the rest not executed).
- D5.M1: Redispatched C1 and C202 name documents outside this round's eight files; not run.
- D5.M3: Redispatched C2, C3, C201, C205, C208 and C210 name documents and docstrings outside this round's eight files; not run.

## Leads

- `tools/policy/policy_lint.mjs`, string literal: re-open it via tools/audit/app_push.sh: A printed refusal names a path that moved to tools/pr/app_push.sh; string literals are D6's units.
- `tools/policy/check-wave-script.mjs`, string literal: class_guess is exactly the tools/audit/bugclasses.json ids: A check's printed name gives the pre-move path of dev/audit/config/bugclasses.json.
- `tools/policy/policy_lint.mjs`, fetchWindowShared: A failed window fetch replaces a complete per-pull-request cache with an empty one; the comment half is finding 01, the behaviour belongs to a robustness seat.

## Exposure

Comments in the eight files cite earlier finding ids and issue numbers. dev/audit/config/bugclasses.json was opened for class ids and lists earlier rounds' finding ids as class instances. The task's redispatched list names files earlier seats left. No register, plan, issue or pull request was read.
