Fix review: blocked 3127a6bff392bdbbdc4bb7604e51a1fa6e80945a mutation-vacuous: R2, R3, R8, R10, R13, R15, R19, R21, R25

bus-nonce: 54b1f56387fe9fca061e65aa6239de67
pending-ci: gate

Round 1, full scope. Every arm of the five finder harnesses that exist reads as the body says, all fifteen hand mutants the body names are killed, and the production edits change no behaviour I could find. The block is on the new counters' tests and on two new counters' answers.

## Block

1. **Nine reverted predicates leave `tests/structure.py` green.** Each is one edit to `tests/structure.py` at this head; the whole program then exits 0 with every row unchanged (`ev/survivors-full-structure.txt`).

   | Mutant | Predicate reverted | Finding it un-fixes |
   |---|---|---|
   | R19 | `live_census`: a convention name is a root only in an HA-loaded module | D7-k1-1 |
   | R25 | `live_census`: a parameter or local is no load of the module symbol | D7-k1-2 |
   | R21 | `live_census.emit_attr`: a load off a literal, builtin-typed local or external import reaches no member | D7-k1-7 |
   | R8 | `_is_untyped_ext_receiver`: the external-import arm | D7-k1-7 |
   | R10 | `live_census.unique_member`: a builtin attribute name is never uniquely reached | D7-k1-7 |
   | R2 | `_unwrap_indirect_call`: `partial` | D7-k1-5 |
   | R3 | `_unwrap_indirect_call`: executor jobs | D7-k1-5 |
   | R13 | `const_names_read`: unaliased `import ...const` | D7-k1-30 |
   | R15 | `function_windows`: a bare annotation is dropped | D7-k1-31 |

   Cause for R19, R25, R21 and R10: `measure()` takes the budget rows from `live_census`, but the checks for D7-k1-1, D7-k1-2 and D7-k1-7 drive `is_dead_symbol`, `bound_references` and `dead_members`, separate copies of the same rules. Driven through `live_census`, the finding's own shape is counted at the head and missed by the mutant (`ev/survivors-measured-path.txt`): R19 `['async_setup_entry']` to `[]`, R25 `['used']` to `[]`, R21 `['clip']` to `[]`, R10 name-kept `['get']` to `[]`. R2 and R3 each mask the other, since one check passes the coordinator to the same `_read` both ways; alone, each drops a private reach from 1 to 0.

   To clear: drive those checks through `live_census`, and give `partial`, the executor job, the unaliased import and the bare annotation an arm each that nothing else satisfies.

2. **`dead_nested_functions` reports live functions dead.** The row is new and stands at 0, so the first legitimate use reds the gate. Three shapes (`ev/spell-head.txt`): a nested function called from a method of a nested class (the walk of a class body passes `{}` as the nested scope); one of two same-named definitions in the branches of an `if` (`direct_nested_map` keeps one id per name); and a nested function registered by its decorator. `dead_class_constants` does the same to a constant read by a later line of its own class body (`_A = 1; _B = _A + 1` reads `_A` dead). No such shape is in the tree today. Resolve them, or state them as limits with a check.

## Findings

- Not a block, by the orchestrator's note on cancelled gates: the new counters lengthen a required check that already runs close to its limit. At this head `governance / policy-docs` was cancelled after 615 s and `tests / graders-head-copy` after 616 s, both against `timeout-minutes: 10` and both inside the field-coverage step (407 s and 468 s in). Those durations fit the job limit rather than the 08:49Z drain: the two jobs started at 08:49:28Z and 09:51:16Z. `tests/structure.py` alone took 27.4 s and 27.9 s at the merge base, 37.4 s and 37.7 s at the head (about 35% more), and that step runs it 8 times with the base's program and 7 with this branch's. Other pull requests' successful policy-docs runs reached 581 s, and #4867 was cancelled at 604 s. The body answers only the `refused=2` outcome, so landing part 1 first may not be enough for the batch to go green. Carry: #4677
- Store and read spellings the counters still miss, none claimed by name in a docstring: `super().__setattr__('_a', v)`, `x.__dict__.update(dict(_a=v))`, `x.__dict__ |= {...}`, `x.__dict__.__setitem__`; `const` reached through the package object, `import_module` or `getattr(const, 'A')`; module bindings inside a `for`, `while` or `match` body or the `else` of `if TYPE_CHECKING`. Carry: #4677

## Evidence

- RESULT classify=RED (rc 1), only `gate`, whose log names only the cancelled policy-docs job (job 158501072095); by the orchestrator's note it is stated as pending, not judged.
- RESULT merge-tree against main 733cc7fc7f: rc 0, clean. Part 1 (`befefe616a`) is not an ancestor of that main.
- RESULT body mutants: 15 of 15 killed. Reviewer mutants: 26 run, 17 killed, 9 survive (`ev/mutants-structure.txt`).
- RESULT eight survivors combined (all but R3, which masks R2), run through the scripts whose closure holds `tests/structure.py`: `structure`, `entities`, `features`, `arch_score`, `arch_score_head`, `class_ratchet`, `doc_claims`, `harness_headers` and `cycle_lane` all exit 0 (`ev/combo-summary.txt`; its first rc=1 lines for `harness_headers`, `cycle_lane`, `arch_score`, `arch_score_head`, `entities` and `features` are my run without the stub path, repeated with it). `stress` was not run. R3 was run alone, through `tests/structure.py` only.
- RESULT finder harnesses, D7-k1 at 288181b434, run at merge base and head: `const` names read absolute 50 to 51 and star 1 to 51; seam spelling, three arms +0 to +4; annotated duplicate +0 to +1; five reflective stores +0 to +1; mixin attributes +0 to +2, both arms. Controls are equal at both ends. All agree with the body.
- `nsb_import_cycle.py` (da8bdeeb) is on neither r12pre find ref the body names, nor on the D7 or D14 verify refs, so its row is not re-derived with the finder's instrument. The cycle check's own mutants (B1, B2, R23, R24) are killed.
- RESULT `tests/structure.py` at the head: 104 rules hold, every row at its budget; at the merge base 84. No existing row rises. `inherited_excess_loc` 889 is a new row, and the body puts to the owner whether it is a raise in substance.
- RESULT Tibber parse, base against head: 840 generated cases, identical. Live-mode entities over five modes with a disagreeing payload copy: identical. The options-page comparison was not repeated.
- RESULT `env_drift.py --all origin/main`: rc 0, 57 scenarios, no unclaimed drift. Claim files, `VERSION`, manifest and notes heading are untouched.
- RESULT CI `tests / mutation`: 2 evaluated, 2 killed, 2 more passed over as pinned; it mutates production only, so it says nothing about item 1.
- RESULT `field_coverage.mjs --self-test` at the head: ok.
- The timings are two alternating runs of each end on an otherwise idle 4-core machine; one earlier pair read 28.9 s and 41.8 s (`ev/structure-timing.txt`). CI's own ratio was not measured.
- The live head moved to a704c9d6c8b0037767b9438e1b8d66b096a12bb6 during this review: one automatic merge of main. `review_carry.py` prints CARRY, `tests/structure.py` is unchanged, and the same nine mutants survive there (`ev/mutants-structure-newhead.txt`). Every other figure here was taken at the first line's head; CI at the new head was not judged.
- The instruments under `ev/tools/` are the reviewer's, not the finder's.
