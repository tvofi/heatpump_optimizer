Fix review: blocked 56c597df98521458ac1e742a34520c424b2a2d92 mutation-vacuous: cut-start-only, cut-end-only

Round 1, full scope, at the handoff. Base 7e94959af0a127d22db05755fe12af788637afbf. The body's head SHA is the handoff's tip.

## Blocking

1. mutation-vacuous: `main()` in `tools/replay/debug_replay.py` decides that a window is cut with `cut=first > held[0] or last < held[1]`, and that decides whether its verdict is void. Each half can be deleted and every check of the module still passes, because every cut window in `_seed_checks` passes both `--start` and `--end`, both inside the bundle.
   - `cut=last < held[1]` (the start half deleted): 0 checks fail. On the two-day synthetic bundle, `--start 2026-01-16T18:00:00+01:00` alone prints `SEED LATER ... by 19800 s` and `smoke_verdict=void` at the head, and `smoke_verdict=pass` on the mutant. That is item 3's defect, back and unnoticed.
   - `cut=first > held[0]` (the end half deleted): 0 checks fail. At the head, `--end 2026-01-15T03:00:00+01:00` alone prints `void`; no check asserts it.
   - The head's behaviour is right in both cases. Asked: one check with `--start` alone and one with `--end` alone, each expecting `void` where no snapshot precedes the start.
   Carry: dismissed: fixed in this pull request, which the block holds

2. harness: the merge order. The body's claim of one conflict is right as text and wrong as a resolution. `R12-EVAL-REGRET-INSTALLS` is not on main. Its current head is eabe16b47c7dfb24c7064b34f9f9a1b11fdf9ef7 (`handoff/r12-merge-regret-installs`).
   - Text, against eabe16b4: one conflict, in `tools/replay/dbg_bundle_gen.py`, at the adjacent `issued_forecasts` and `lifecycle` keys, as the body says. `D15.md` merges cleanly. (Against the older 5817ec64, `D15.md` conflicts too.)
   - Resolved as the body says, both lines kept and `lifecycle` as `log.rows`, `dbg_bundle_gen.gate_checks()` raises `TypeError: cannot create weak reference to 'types.SimpleNamespace' object`. That group's `recording_tick` calls `debugger.collector_for(self)`, which reads a `WeakKeyDictionary`, and then `self.entry.entry_id`. This branch's new `_built_bundle` stands the coordinator in with `SimpleNamespace(hass=FakeHass())`, which has neither weak references nor an `entry`. `tests/entities.py` calls `gate_checks()` with no guard, so that script would stop there.
   - It does not fail at this head. It is asked in the same push because the merge of main would otherwise need an edit the body says it does not.
   - Asked: a small class for the stand-in in `_built_bundle`, holding `hass` and an `entry` with an `entry_id`. With that edit and nothing else, the resolved tree's `gate_checks()` fails 0. Then correct the Forward-carry line.
   Carry: dismissed: fixed in this pull request, which the block holds

## Verified

- Mutation proof, re-run with the reviewer's own driver: 25 mutants, 22 killed, 3 survived; the unmutated controls fail 0. Both PROOF lines and the four hand mutants on `d15_restart_gaps.py` are killed as the body says. The third survivor is the first note below.
- `LifecycleLog.__init__`'s `self._coordinator = None` is equivalent, by reading: `cycle` assigns it on its first call before any read.
- Both ends, two-day bundle: 96 rows at each; 0 carry a `version` at the base, 96 at the head. Rows differ only in `version` and the two solve times; stores and replay half are equal. `lifecycle` is empty at the base and holds one `start` at the head. `restarts_logged=0` at the head.
- `--restart 2026-01-15T12:00:00+01:00=9.9.9`, one day: one `RESTART`, `version=9.9.9`, 24 rows on the old release and 25 on the new.
- Uncut replay, base and head: 96 cycles, `agreement=26`, `pass`; the output differs only by the three seed lines.
- The body's six-hour window: 12 cycles and 0 offenders at both ends, `pass` at the base, `seed_minus_start_s=84600` and `void` at the head. With a snapshot planted at the start: `seed=snapshot`, `seed_minus_start_s=0`, `seed_missing=away,energy,slab_state`, `pass`.
- The snapshot's document shapes match the coordinator's `_learner_snapshot_payloads` and the stores' own keys.
- `env_drift.py --all` against the merge base: no unclaimed drift, no stale fixture, 57 scenarios. `VERSION`, notes, goldens, budgets and `custom_components/` are untouched, so no axis of the D12 matrix is reached and no actuator write changes.
- `structure.py` passes; `closure.py selftest` passes 137 pins; `rules_sync.mjs --check` ok; `D15.md` 38 lines and 826 tokens, caps 40 and 832; `scopes.json` is byte-identical to 69b4891c and `check_scopes.py` reads ok.
- Class: the release-tag rule has no other site. A search of `tools`, `tests`, `dev/governance` and `dev/audit/harnesses` for `for-each-ref` over tags finds no second reader that takes the newest tag as a release.
- `git merge-tree --write-tree` with `origin/main` at 0ad00ad3c490ca5b405179bdf6f703acc335f069 exits 0.
- `python3 tests/entities.py` at the head: `ALL 3302 ENTITY CHECKS PASSED`.

## Judgement the body asked for

- An uncut replay that keeps its verdict follows the group's text, which says the full-length window must not change. `SEED LATER` states the residue. Accepted.

## Not verified

- The body's 95, 47 and 48 sample counts: 95 is confirmed in the final stores. The other two have no committed harness, and were not re-derived.
- The tool-drawn 22 survivors of the body were not redrawn.
- pending-ci: gate (no pull request yet).

## Notes

Note: harness: with `--trace`, `held` is the trace's own window, so an uncut trace that starts after the replay half does would keep a counting verdict while `SEED LATER` prints. No check covers `--trace` seeding: reading `held` from the replay half instead fails 0 checks. On the synthetic bundle both windows are equal.
Carry: dismissed: the uncut rule the group sets applies to a whole trace as well

Note: harness: `seed_missing` names whole stores only. The accuracy document built from a snapshot has no `dhw_accuracy`, `peaks` or `mode`, which start empty with no line saying so.
Carry: dismissed: a snapshot holds none of them and the verdict counts do not read them

Note: harness: the mutants and window cases are the reviewer's own instruments, not a finder's; the group's items came from the plan by reading, with no finder harness.
Carry: dismissed: disclosure of the instrument only

RESULT mutants_survived=3 unit=count of=25
RESULT merge_conflicts_vs_eabe16b4=1 unit=count
RESULT resolved_merge_gate_checks=raises unit=verdict expected=pass
