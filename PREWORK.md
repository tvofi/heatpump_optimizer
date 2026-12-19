STATUS: READY

Issue: #4496 (D1-k3-1). Branch: prework/r12/4496.
Base SHA (origin/main at branch cut): 346ae68de9e2cdf7ddaffe199717bb5b7afb1b34
Head SHA (code measured): 1b51debb6a4207ea9b2ac80d53d27e86c0334eb2  (this PREWORK.md commit sits on top of it and changes no code)
Measured: 2026-12-19T22:17Z, linux sandbox.

## Fix
- custom_components/heatpump_optimizer/store.py, QuarantiningStore: a key whose
  async_load raised (anything but the downgrade refusal and the migration hook's
  NotImplementedError, which is a read at a version no migration reads and keeps
  its reset-and-save behaviour) joins a new keyed set _UNREAD; async_save refuses
  that key, beside the existing _NEWER_ON_DISK refusal, until a later read lands.
  The except now covers the whole read body (sanitize, unflag, bound, off-domain).
  The failure is a WARNING naming the key, latched by log_latch.log_held on hass
  (WARNING once, DEBUG while held, INFO "Resolved" on the next landed read).
- custom_components/heatpump_optimizer/room_record.py, _load: a failed read
  returns with rec.loaded False, so the next cycle reads again (duty_switch._load's
  shape) instead of adopting an empty ring for the process lifetime.
- Alternatives not taken: per-loader except-arm edits (23 loaders, each a parallel
  mechanism; the store is the single persistence boundary and already owns the
  pending-read and newer-document refusals); a room_record "persist only when
  loaded" guard (tried; mutant SURVIVED because the store refusal already covers
  it, so removed).

## Harness before / after
Harness files: refs/heads/r12pre/find/D1-k3 at a338a4241e0b756e15cc5ea7642e3cc4ce7dbfaa, dir dev/audit/rounds/round12pre/D1/k3/,
copied into the worktree at that path for each run and removed after (not committed).
sha1: ex2/failed_read_then_save.py 06453d596d074b8db418474b7f70a1b8101acf0a;
ex3/legionella_load_failure_overwrite.py ce0e7fca554bf7e898201ccb4ddd093ddc81ee85;
ex4/room_history_lost.py 26f4a9f19652258a9f9529d9bd6a2d9c38c8c5c0.

Commands:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex3/legionella_load_failure_overwrite.py [--perturb]
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex2/failed_read_then_save.py [--perturb]
  PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12pre/D1/k3/ex4/room_history_lost.py [--perturb]

Before (origin/main 346ae68de9e2cdf7ddaffe199717bb5b7afb1b34):
  ex3: records_overwritten=1, persisted_age_days=0.0, persisted_owned_switches=0; control_records_overwritten=0, control_persisted_age_days=6.0
  ex2: hours_lost_fault=24, samples_kept_fault=0, draw_events_kept_fault=0; null: hours_lost_null=0, samples_kept_null=40, draw_events_kept_null=3
  ex4: rows_after_injected=12; null rows_after_null=113
After (head 1b51debb6a4207ea9b2ac80d53d27e86c0334eb2; ex2/ex3 unchanged since 743532dbef, ex4 re-run at 1b51debb6a4207ea9b2ac80d53d27e86c0334eb2):
  ex3: records_overwritten=0, persisted_age_days=6.0, persisted_owned_switches=1; control 0 / 6.0
  ex2: hours_lost_fault=0, samples_kept_fault=40, draw_events_kept_fault=3; null 0 / 40 / 3
  ex4: rows_after_injected=113; null 113
  --perturb at head reads the same as head for all three (the perturbations emulate the fix).
Note: ex4 injects above QuarantiningStore.async_load (it replaces the method), so
the store guard cannot see its fault; ex4 reads fixed through the room_record change.
The store guard is measured by ex2/ex3 (fault raised from the base Store, the
production route) and by finite_boundary.py's unread arm.

## Tests (failing first)
- tests/finite_boundary.py _unread_arm: every store loader in LOADERS (23, held
  equal to the derived boundary set by the existing "every derived boundary is
  wired" check) read once with the base Store raising HomeAssistantError; the
  document must survive the load, a save by the reading instance and a save by a
  fresh QuarantiningStore of the key; a WARNING must name the key; control: a
  landed re-read lets the next save land.
  At base code: 2 of 141 FAILED (overwritten = all 23 stores at save and
  fresh-save, plus dhw_legionella@load and away@load; unwarned = all 23); control ok.
  At head: ALL 141 FINITE BOUNDARY CHECKS PASSED.
- tests/features_inputs.py span "#4496: an unreadable room history is read again,
  never saved over" (home seam by features_freeze.py's module table: inputs;
  tests/features.py is frozen and refused the span there): ALL 158 PASSED at head.

PROOF custom_components/heatpump_optimizer/store.py:1122 GUARD_OFF: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/store.py:1054 STMT_DEL: killed by tests/finite_boundary.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/room_record.py:73 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
(store lines are not LINE_REVERT in --list: the except was restructured; the two
store mutants are the guard and the mark, by hand-chosen operator. Line numbers
are at head 1b51debb6a4207ea9b2ac80d53d27e86c0334eb2.)

## Seam enumeration (fixer.md step 8)
Rule A: grep -n -A3 'await .*async_load()' custom_components/heatpump_optimizer/*.py | grep 'except Exception'
  -> coordinator.py:4630, coordinator.py:8258, dhw_learning.py:469, duty_switch.py:653,
     room_record.py:71, slab_keep.py:56, store.py:951 (load_mapping)
Rule B: python3 tools/audit/enumerate.py d1-excepts | grep -E 'load|_load' (broad arms):
  + legionella.py:264, settings_index.py:140 (load_translations: reads a translation
  file, no Store, no save: not in class)
Rule C (which stores the guard covers): grep -n 'Store\[\|Store(' custom_components/heatpump_optimizer/*.py
  minus QuarantiningStore/DhwStore -> only LedgerStore, a QuarantiningStore subclass.
Disposition: every Store-backed seam is closed by the store-level refusal and
driven by finite_boundary.py's unread arm (23 loaders); room_record additionally
re-reads. duty_switch was already correct.

## Tests run (head unless stated)
- scoped gate: GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=346ae68de9e2cdf7ddaffe199717bb5b7afb1b34 ./tests/run.sh at
  b7c92e6691: MODE: SCOPED -- 32 script(s) run, 11 scoped out; 30 passed,
  2 FAILED: tests/entities.py (features.py freeze: the span added to the frozen
  file) and tests/doc_claims.py (comment ratchet: a docstring sentence over 40
  words in finite_boundary.py). Both repaired at 1b51debb6a (span moved to
  features_inputs.py, sentence split); then at 1b51debb6a4207ea9b2ac80d53d27e86c0334eb2: tests/entities.py ALL 3238
  PASSED, tests/doc_claims.py ALL 476 PASSED, tests/finite_boundary.py ALL 141
  PASSED, tests/features_inputs.py ALL 158 PASSED. tests/features.py at
  b7c92e6691: ALL 6489 PASSED (byte-identical to base at head).
  golden.py (GOLDEN_MODE=drift) passed in the gate run; no claim files touched.
- python3 tests/structure.py: STRUCTURE RATCHET PASSED (no budget touched).
- python3 tools/audit/archscore/score.py --diff 346ae68de9e2cdf7ddaffe199717bb5b7afb1b34: Architecture score: dS +0.0000 NULL
- closure scope at head: MODE: SCOPED -- 32 script(s) run, 11 scoped out.

## What the round-12 fixer must still do to open the PR
1. Delete this PREWORK.md (a new unclassified tracked file: tests/entities.py would
   refuse it as forcing the FULL suite).
2. Re-run steps 2-8 at the round's own merge base (main will have moved); re-take
   the harness before/after and the three PROOF lines at the PR head.
3. tools/pr/prepr.sh (PREPR_SKIP_CLOSURES=1), node tools/policy/brief_lint.mjs,
   tools/pr/ci_predict.py; not run here.
4. D12 matrix (fixer.md step 17): the change is config-independent (the store
   boundary and room_record apply on every install); state that, with golden.py
   drift-mode byte-identical as the null control.
5. Residual, for the fixer's decision: LegionellaGuard.async_load still sets
   last_cycle = now in memory after a failed read, so the anti-legionella cycle is
   postponed within that process (no longer persisted). Carry: #4496 fixer decision.
6. Body: Closes #4496; PR via tools/pr/app_push.sh (hpo-author), handoff per fixer.md step 6.
No budget raise and no policy-file change is needed.
