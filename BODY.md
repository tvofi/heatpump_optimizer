R11-INSTR-ref-names. Roster group ids are mixed case. `cloud_dispatch.py` built design refs in the id's case (`topic = group_id`), and `roster_lib.branch_of` lower-cased the id, so origin ended up holding refs that differ only in case. `topic_grammar.py` now owns the one composition of a ref name from a group id. `ref_topic` produces lower case. `roster_lib.branch_of` and the design roles in `cloud_dispatch.dispatch_group` both take their names from it.

Readers resolve a held ref in either case (`topic_grammar.resolve`, `cloud_dispatch.held_ref`), and refuse when origin holds two spellings. Two writers refuse a name that collides, ignoring case, with a ref origin holds (`topic_grammar.case_twins`, ancestors counted):
- `cloud_dispatch.dispatch_group` checks the seat's dispatch ref and its return refs, listed by `seat_refs`.
- `handoff_push.sh` checks the PR head `fix/<topic>`.

`topic_grammar.py census` lists every colliding set on origin. It is a dry run: archiving is the orchestrator's job. Carry 1's grammar half is also here:
- `branch_topic` strips one `handoff/` or `fix/`, so a `fix/` resume branch gives a topic with no slash.
- `part_topic` sets `<base>-p<N>` and never appends a second suffix.

`_topic_of` and the `--part` composition use both. The dispatch-side carries stay with R11-CARRY-DISPATCH. `carry_audit.py`'s `GROUP_TOK` is untouched (R11-CARRY-PREDICT): it can import `topic_grammar.ref_topic` / `case_twins`.

`roster_lib.py` now imports `topic_grammar.py`, and `handoff_push.sh` runs it. So topic_grammar is added beside roster_lib in the places that restore or copy it:
- the `wave-script` restore list in `governance.yml`, which `agreement_py.py --restore` derives;
- `pr-contract.yml`'s restore list;
- `prepr.sh`'s carry_line arm;
- `pr_args.sh`'s snapshot and `copyin` lists.

The `topic-grammar`, `handoff-push` and `roster-library` self-test scopes were re-recorded (`tools/ci/selftest_scope.py record`). `cloud_dispatch.py` reads the grammar's `TOPIC` instead of three copies of the pattern.

Alternatives considered:
- (a) Compose in the id's case. This lost because the handoff, wip and body refs (`branch_of`) and every reader in `orchestrator_tick.py` and `owed_watch.py` already key on lower case.
- (b) Drop the local duplicate before each fetch (the carry-0 prototype `casedup_fix.sh`). This lost because it repairs one clone per fetch and leaves the writer creating new pairs.

## Head

0133416c52c36a63418b674b24398a53e52ceb2d (base 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc = origin/main at 2026-12-02).

## Mutation proof

Each mutant was applied to a `git archive HEAD` copy, and the owning self-test was run on it. All 9 were KILLED:
- `case_twins` `if a != b` -> `if False` (mut:tgcase): FAIL `case_twins: the name in another case, and an ancestor in another case, collide…`, FAIL `case-twins CLI…`, FAIL `a held upper-case ref refuses its lower-case twin, read from a real origin in a case-sensitive directory`.
- `resolve` `if len(same) > 1` -> `if False` (mut:tgtwo): FAIL `resolve: a held spelling is read in either case, an unheld name is itself, two spellings refuse`.
- `ref_topic` `.lower()` removed: FAIL `ref_topic: a mixed-case id composes one lower-case spelling…`.
- `resolve` returning the composed name: FAIL `resolve…`, FAIL the git arm.
- `part_topic` appending to the topic: FAIL `part_topic: a part suffix is set, never appended twice`.
- `branch_topic` without `fix/`: FAIL `branch_topic: one handoff/ or fix/ off…`.
- `cloud_dispatch` `if twins:` -> `if False:` (mut:cdtwin): FAIL `a seat whose return ref origin holds in another case is refused, naming both spellings`.
- `cloud_dispatch` design topic reverted to `group_id`: FAIL `a designer's ref is dispatch/designer-<group>…`, FAIL `the designer's text allows design/<group> alone…`, FAIL `a design reviewer pins the design tip…`.
- `handoff_push.sh` guard, its collision arm `1)` emptied (mut:hptwin): FAIL `a PR head origin holds in another case is refused, and nothing is pushed`.

Diff mutants were run with `tools/audit/seat/mutant_run.py --in-place --diff <merge-base>...HEAD --path <file> --cmd <the file's own self-test>`, one file per run. `cloud_dispatch.py` additionally ran in a `--copy-tree` copy. Every added production line that survived the first pass now has a killing check:
- the `dispatch_ref` TOPIC guard;
- `refused_call`'s null side;
- `branch_of`;
- `TOPIC`;
- the `ref-topic` and `census` CLIs.

The `topic_grammar` lines were killed by the CLI and TOPIC checks, and `roster_lib.branch_of` by the new branch_of check. `roster_lib`'s `sys.path.insert` CALL_DEL is killed under `python3 -I tools/audit/seat/cloud_dispatch.py --help`. What remains is listed under `## Unpinned sites`.

## Unpinned sites

- Deleted `check(...)` / `ck(...)` statements and fixture calls inside the self-tests are self-test code. They are not production sites:
  - `cloud_dispatch.py` `_group_checks` survivors, the `check(...)` lines and the `_publish` of `approve {'a' * 40}`;
  - `topic_grammar.py` `self_test` `ck` lines;
  - `roster_lib.py` `_self_test` `check` lines.
- `cloud_dispatch.py` `.split("\n", 1)[0]` -> `2` in the verdict read: equivalent, because the first line is the same.
- `topic_grammar.census` `range(1, …)` -> `range(2, …)`: equivalent on `ls-remote` input, whose first component is always `refs`.
- `topic_grammar._git_arm` `1 if kind == "case-insensitive"`: run only where a folded directory exists. None exists on this host (see `## Figures`), so a macOS seat or `$HPO_CASEFOLD_DIR` kills it.
- `topic_grammar` self-test scaffolding: `cli_in`'s stdin restore, `case_insensitive`'s probe removal and return, `sys.path.insert` index, `shutil.rmtree`. Cleanup and equivalents.
- `roster_lib.py` `sys.path.insert(1, …)` index swap: equivalent.
- `cloud_dispatch.py` `refused_call`'s `return False` deleted: equivalent, because `None` is falsy.

## Null control

- A group id already in lower case composes the same name with the fix and with it reverted. The `ref_topic` check asserts `ref_topic("R11-INSTR-ref-names") == "r11-instr-ref-names" == ref_topic("r11-instr-ref-names")`. The reverted design composition was `group_id` itself, and `branch_of` was `.lower()`.
- `cloud_dispatch` self-test: once the old spelling is gone, the same seat is dispatched again (`dispatch() == line`). With neither design spelling held, the reader finds no design.
- `handoff_push.sh` self-test: `run open` with no twin pushes once.

## Figures

- Case-colliding sets on origin at 2026-12-02: 6. Command: `git ls-remote origin | python3 tools/audit/seat/topic_grammar.py census`, run at the head; the base has no census. The independent count from `git ls-remote origin | awk '{print $2}' | grep -v '\^{}$' | awk '{print tolower($0)"\t"$0}' | sort | awk -F'\t' '{c[$1]++} END{for(k in c) if(c[k]>1) n++; print n}'` agrees: 6, all full-name pairs and no ancestor-level set. The sets are:
  - `design/` and `design-verdict/` `R11-OUTSIDE-HYBRID-SOURCE`
  - tags `archive/design/`, `archive/design-verdict/` and `archive/dispatch/design-reviewer-` of `R10-CLONE-2238`
  - tag `archive/dispatch/design-reviewer-R10-WHY-NOW-WIDGET`

  This PR archives nothing, so the count after merge stays 6 until the orchestrator archives them. What the PR changes is that no seat dispatched or handed off through these instruments writes a new pair.
- Seat ledger lines naming a case collision: not measured. `$HPO_STATE_DIR` is unset in this container and `~/.local/state/hpo/cloud-relay.log` is absent (`ls`). The carry's figure of 33 is the planner's, and the carry-0 prototype is unreachable for the same reason.
- Carry 0 re-measured, harness `$SCRATCH/harness.py` sha1 f22005f9b588 (out of tree, a one-off probe). It builds an origin holding `design/<spelling>`, then calls `cloud_dispatch.design_tip(repo, "R10-BIG")`:
  - `r10-big` (the designer's lower-case push): base MISSED, head FOUND.
  - `R10-BIG`, the null control: base FOUND, head FOUND.
- Case-insensitive directory arm: not run here. Linux tmp is case-sensitive. `mount -t tmpfs -o casefold=utf8` was refused ("wrong fs type, bad option") and `chattr +F` was refused ("Operation not supported"). `topic_grammar._arm_dirs` runs the git arm in the temporary directory, which is folded on a macOS seat, and in `$HPO_CASEFOLD_DIR` when that is set. The arm asserts one held ref in a folded directory and two in a case-sensitive one. The grammar refusal reads the same in both.
- Class seams, enumerated with `git grep -nE '(handoff|handoff-wip|handoff-body|design|design-verdict|dispatch|fix)/[a-z-]*\{[^}]*(gid|group|group_id)[^}]*\}|"(handoff|fix|design|design-verdict)/" *\+ *[a-z_]*(gid|group)|(gid|group)[a-z_]*\)?\.(lower|upper)\(\)' -- 'tools/*.py' 'tools/*.sh'` at the base, plus `roster_lib.branch_of`:
  - `cloud_dispatch.py` design_tip, design_approved, round_context, design_line, the dispatch_group refusals and the verdict read: closed here.
  - `roster_lib.branch_of`: closed here.
  - `orchestrator_tick.py` near `gid.lower() in have`, and `owed_watch.py` design and design-verdict lookups: already case-insensitive readers.
  - `gantt_drift.py` `[group.lower()]` and `merge_train.py` `m.norm_group` stub: comparison keys, not refs.
  - `handover_prompt.py`, `plan_table.py` and `resume_doc.py` `_fixture_roster`, and the `orchestrator_tick.py` fixture `ls` lines: self-test fixtures.
  - `bus.sh` `push_design` / `push_design_verdict`: take the topic as given, which the dispatcher now names.
- Predicate domain for `case_twins` / `resolve`: 17,645 origin ref lines through `census` at the head, plus the self-test cases. The cases cover the same name, the name in another case, an ancestor in another case (`Fix/b` against `fix/a`), a distinct name, two spellings, and peeled `^{}` lines dropped.
- Self-tests at the head:
  - `topic_grammar.py --self-test`: 23 ok.
  - `cloud_dispatch.py --self-test`: 194 checks, 0 failed.
- `roster_lib.py --self-test`: 126 checks, 0 failed.
  - `handoff_push.sh --self-test`: 7 checks, 0 failed.
- Gate scope (`tests/closure.py select --diff <merge-base>`): `MODE: SCOPED -- 2 script(s) run`. `tests/doc_claims.py` printed ALL 449 checks PASSED and `tests/entities.py` printed ALL 2851 ENTITY CHECKS PASSED, both with `PYTHONPATH=tests/hastub`.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- `bash tools/pr/prepr.sh --self-test`: 576 passed, 0 failed.
- `bash tools/audit/seat/pr_args.sh --self-test`: 262 checks, 0 failed.
- `python3 -I tools/policy/agreement_py.py --restore`: 23 closure file(s), 23 covered, 0 missing.
- `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head origin/main`: FAIL target nonproduction_merges 454 <= 430 + band 5. The head reads the same, so this is inherited from main and not from this diff.
- `tools/audit/archscore/score.py --diff <merge-base>`: `Architecture score: dS +0.0000 NULL`.

## Red checks

`governance / policy-docs` is predicted red, on the machinery ratchet: `FAIL target nonproduction_merges 454 <= 430 + band 5 (295 merge(s) past anchor b3831ff64eca)`. The red is inherited from main. `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head origin/main` prints the same FAIL with the same figures (454, 295), and this branch adds no merge commit. A cheaper detector already exists: this ratchet in `prepr.sh` refuses at the base itself, at about 25 s per run. Nothing is built here, because the metric counts merges on main, which this branch cannot move. Prepr's only remaining REFUSE is this arm.

## Forward-carry

none

## Friction

none
