Fix review: blocked fda332325547cdce2e6a8581738d243c9ed68890 class-open: features_freeze.canonical misses an alias copy whose def also binds the import-bound name in an inner scope

bus-nonce: rev4030-1796253049

## Block

The block is the same as the first round's verdict at `49863b1516`. It is still unresolved: this head only merges main into `49863b1516`. `git diff 49863b1516 fda3323255 -- dev/audit/harnesses/features_freeze.py` is empty, and the body neither addresses it nor dispositions it.

`_global_reads` treats a name bound anywhere in the top-level statement as local to the whole statement. Suppose the copied def also binds the import-bound name in an inner scope (an inner parameter or a comprehension variable). Then `canonical` leaves the reference file's outer read `X` as written, while the seam's alias `Y` is spelled `a.X`. The dumps differ, so the copy passes as the script's own. That is the defect class this PR closes (process state (c)), on a part of the input domain that `null control (copy, the import forms)` does not drive. Its edge row `a parameter of the import's name` covers only a def whose sole use is the parameter.

Reproduction at this head (`ev/shadow.py`, `ev/shadow_head.log`, calling `copies(seam, [frozen, plants])` from a worktree at fda3323255):
- RESULT inner-param shadow, seam `from a import X as Y`, frozen `from a import X`: `[]`. A copy is expected.
- RESULT the same with no alias (control): `['f']`.
- RESULT comprehension shadow, `return Y(), [X for X in range(3)]` against `return X(), [X for X in range(3)]`: `[]`. A copy is expected.
- RESULT the same with no alias (control): `['f']`.

To lift it: spell only the reads that resolve to module scope. Use a scope-aware read set, or leave a name that the statement also binds locally unspelled on both sides. Then add a row driving an import-bound name both read at the outer level and shadowed in an inner scope, aliased and not.

## Round

First round (packet: `Review scope: full (first round: no --reviewed-head)`). Role contract current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty; merge base = origin/main = `7c9ffb609d`.

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main fda3323255` exits 0, so no conflict.
- RESULT step 5: VERSION, the manifest version and RELEASE_NOTES.md are not in the three-dot diff. Neither claim file is in it either (step 4: no golden or claim file moves).
- RESULT step 1, mutation proof (guard). The reviewer's driver `ev/ffz_drive.py` execs tests/entities.py's freeze section from `R.section("The tests/features.py freeze` up to the `budget_raise_gate` import, over each mutated worktree. Unmutated head: `RESULT ok=10 fail=0` (`ev/mutant_none_head.log`). Mutants (`ev/mutant_m*.diff`, logs beside them):
  - m1, `reads = set()` in `canonical`: ok=7 fail=3. The failing checks are the resolution rule, aliases and import forms.
  - m2, the tests/plants.py bare-name case in `_origin_text` dropped: ok=7 fail=3. The failing checks are copy, the resolution rule and aliases.
  - m3, the attribute join in `_Origins.visit_Attribute` dropped: ok=9 fail=1. The failing check is import forms, on the module-import against from-import pairs.
  - m4, `spelling = {}`: ok=9 fail=1. The failing check is copy, with the planted `_PaCoord` unrefused.
  - m5 is the reviewer's own, not in the body: the `if name in seam_imports: return True` shortcut in `resolves` dropped. Result ok=7 fail=3. The failing checks are the resolution rule, aliases and import forms.
  
  m1 to m4 match the body's mutation table check for check. No survivor.
- RESULT step 2/3, the harness at both ends with its null. The head's `dev/audit/harnesses/r11_arbiter_plant_alias.py` was re-run for 9 rows (`ev/harness_rows.txt`).
  - Every body row reproduces with the head's guard (`fda3323255`) in place of `f0ef3c3481`, which the body states carries an identical guard: base 5b5d86ff/guard base gives 0 copies; base/guard head gives 2 (`_dhw_ctx,_hsr_opt`); head/guard head gives 0; head/guard base gives 0; control A/guard base gives 0; control A/guard head gives 1 (`_t2_coord`); 7144d7884c/guard head gives 3 (`_dhw_ctx,_hsr_opt,_t2_coord`); 7144d7884c/guard base gives 0.
  - Added: the current merge base 7c9ffb609d/guard head gives 2. Nothing new joined the copies since 5b5d86ff.
  - The null holds: the merged text rule refuses nothing on any tree. The harness moves under its own perturbation (control A, 0 to 1). This harness is the fixer's, built in this PR (step 9). The finding's harness is the guard's own entities.py null controls, which the mutants exercise.
- RESULT step 6, class and attacks. The reviewer's attacks are `ev/attack.py` and `ev/attack_head.log`, run directly on `copies` at the head:
  - `from pkg import mod`/`mod.X()` against `import pkg.mod`/`pkg.mod.X()` is a copy (['f']).
  - The same against `pkg.other` is not a copy.
  - The same attribute from another module under an alias is not a copy.
  - A tests/plants.py alias whose frozen-file twin reads another origin is not a copy.
  
  The body names the class domain as the 32-pair form grid plus 4 edge rows in tests/entities.py, and m1, m3 and m5 each redden it. The class is one seam, the guard's comparison. The reviewer's own attacks missed the shadow seam: its nested case renamed the inner parameter, which changes the text. The seam above is the first-round reviewer's, re-measured here.
- RESULT step 10: the forward-carry p2-t2coord is on `handoff/audit-r11-roster` (`dev/programme/rosters/wave-r11-groups.json`) in R11-OUTSIDE-START-APPROACH's brief. It states its control, the head `7144d7884c` refused on three names, and the reviewer re-measured that as copies=3.
- RESULT step 14: the `lines` budget moves down, 106609 to 106452, and is earned by the moved plant statements in the diff (`wc -l tests/features.py` falls by 157 in the diff). `tests/closures.json` gains `tests/golden.py` for features_surface (the re-recorded closure the body names) and the new harness on a listed set. Neither the structure nor the arch score was re-run here: the CI lanes arch-score and structure own them (tvofi 2026-09-30).
- Not re-derived by the reviewer, cited from CI or the body:
  - the 17-statement move set (spike `plant_closure.py` at 3a7469572f);
  - the 23-name cross-span count;
  - the tests/features.py full-run identity;
  - the two plant mutants (`_pa_enter_off` restore hook, `_r11ar_ok`).
  
  The moved code's behaviour is CI's tests lane at this head, still pending.
- RESULT the prior verdict at 49863b1516 is copied to `ev/prior_verdict_49863b1516.md`, because this push replaces it on the shared probe ref `probe/rev-4030-rev4030-`.
- CI: classify printed `WAIT fda332325547cdce2e6a8581738d243c9ed68890 pending: gate red: none` from 23:16 to 23:47 UTC (`ev/classify_poll.log`, `ev/classify_last.txt`). The `gate` check run 143872030943 is red only as `FAIL run(s) [46985001603] at this head are still being judged; their gate decides`. `tests / nightly-status` failure is outside `owed-reds`, so it is owed nothing. `governance / policy-docs` was answered in the body as inherited from main.
- Packet refusal at render: `introduced-red: unreadable ... instrument-self-tests in_progress`, superseded by the live read; classify decides.

## Findings

- Note: record-label: dev/programme/delivery/4030.md labels this PR `R11-CARRY-TICK-OWED: carries` though it is group R11-ARBITER-PLANT phase 2. This is paperwork in the delivery record, not in code. Carry: dismissed: the delivery record row is the orchestrator's to write at merge (delivery-status-tracking.md)
