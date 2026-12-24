Fix review: blocked beb3f686027fa4b67d70ad6eea1ae60b19e6d042 class-ratchet: merged with origin/main b669484abf the P7 row counts 32 seams over its recorded 31, the new one is this diff's min() in store.py _bound_leaf

R12-SEAM-entry-config-F, first review. Reviewed against the merge base 7e94959af0a127d22db05755fe12af788637afbf and the body on handoff-body/r12-fix-entry-config-f (39991001), which names this head.

## Blocking

### 1. The class ratchet turns red once main is merged in

`tests/class_ratchet.py`, a gate script (`tests/run.sh:704`):

| Tree | P7 seams | Result |
|---|---|---|
| origin/main b669484abf alone | 31 (recorded 31) | passes |
| this head alone | no P7 row or enumerator on its base | passes |
| this head merged with b669484abf (tree 4da4afab) | 32 | `FAIL P7: seams=32 above its recorded 31 (#3786)`, the only failed class. P1 reads 73 (recorded 75) and N-stale-step-actuation 25 (recorded 26), both lower |

The two seam lists differ in `_bound_leaf` alone. Main has `when <= limit`. The merged tree has that and `store.py:225`, `min((limit.astimezone(z).replace(tzinfo=None) for z in ...))`, which orders two naive wall times. Main gained the P7 row and `p7_dst_compare.py` after this branch forked, so no run on the branch could show it.

This is a red of the merged tree and not of the branch being behind main. I read no wrong clamp out of the `min` itself: the instant arm passes at offsets of -8, 0 and +9 hours.

One way out, tried on the merged tree: choose the zone by its offset, then convert once.

    zone = naive_zone or min((timezone.utc, dt_util.DEFAULT_TIME_ZONE),
                             key=lambda z: limit.astimezone(z).utcoffset() or timedelta(0))
    limit = limit.astimezone(zone).replace(tzinfo=None)

P7 then reads 31, and the six D1-s2-71 to D1-s2-74 checks of `_load_admission_arm` pass. That is my edit, checked no further than that. The next head needs `python3 tests/class_ratchet.py` run on a tree that holds current main.

Carry: dismissed: returned to the fixer in this verdict

## Merge with main

Textually clean: `git merge-tree --write-tree origin/main beb3f686` exits 0, no conflict and no claim file involved. It is not clean in meaning, by item 1.

Main moved to 78ae7f5d9a (#4892) as this was finished. Re-measured there: the merge is still textually clean, P7 reads 31 on main and 32 merged, and `check_scopes.py` passes merged. The suites were run on the b669484abf merge only.

## The scope edit (tools/release/** from D5 s2 to s10): sound

`tools/audit/check_scopes.py`, cap 4500 units:

| Tree | s2 | s10 | Result |
|---|---|---|---|
| merge base | 4501 | 3827 | FAIL |
| head with the old scopes.json | 4505 | 3827 | FAIL |
| head | 4333 | 3999 | ok |
| merged with main | 4372 | 4019 | ok |

- Nothing loses its auditor. `tools/release/` holds one tracked file, `stamp.py`; s10 takes it with the same steps, M1 to M4. The coverage line reads `unclassified=0` at every tree.
- The file is identical to main's own, which already carries the move, so the edit adds nothing to the merge.
- The commit subject says this group's checks put s2 over the cap. The base was over already, at 4501; the body says so correctly.

## Setup combinations, with the null control

- My probe: 2160 cases, every layout by every plumbing answer (absent included) by one or two zones, hot water and wood, stored in data or in options. A settings reset loses each of the three answers in 1440 cases at the base and in none at the head.
- Entity lists: 1 of 3 dropped at the base (`heat_pump_fault_text_entities`), 0 at the head. Undo restores the plumbing and the lists for `settings` and `both`.
- The head's tests over the base's production files: `tests/features_inputs.py` fails 4 of 190, the four the body names, and only the joined and the jacketed setups move. `_load_admission_arm` fails the four checks the body names; the D1-s2-71 check passes there, which confirms that item does not reproduce.
- Room source, 1 day ahead of the clock, naive or aware, in three zones: 86400 s ahead at the base, 0 at the head; a naive local stamp 5 minutes old is unmoved.

## Finders' harnesses, base then head

- `s11/h.py reset_menu_not_applied_nothing_changed` (sha1 cf16e446): snapshot ring 0->1 and the restore target is the undo point; then 0->0 and it is not.
- `s6/h_de.py factory_reset_keeps` (sha1 657e9542): the fault-text list dropped, then kept.
- The D1-s2, D17-s3 and D7-s3 items have a text on design-input/r12-finding-texts but I ran no finder's harness for them. Their readings here come from my probe and the PR's own checks.

## Mutants, my own driver

One edit at a time in its own worktree of the head, each script green on the unmodified head. 12 of 12 killed, no survivor.

- `tests/features.py`: undo point taken before the unload.
- `tests/features_inputs.py`: exchanger out of the wiring table; the `_entities` suffix off the kept rule; the stop listener not hooked, or not released at unload; a sample window without its list test.
- `tests/finite_boundary.py`: flags admitted as before; a naive instant held to UTC alone; a declared instant's other spellings skipped; reads tracked per object; health read after the unload; a cancelled read setting no mark.

## Ratchets and figures

- No `*_budgets.json`, closure, golden, claim file, `VERSION`, manifest version or notes heading is in the diff. The structure ratchet passes at the head and merged. `features_freeze.py --check` holds.
- 16 pins of rewritten lines are deleted and one survivor triage is added, `if TYPE_CHECKING:` in room_record.py. The triage is right: the guard is false at run time and annotations are not evaluated.
- `env_drift.py --all` against the merge base: `NO STALE FIXTURE`, all 57 compared. 56 differ from the committed files in float values alone, which the script reports and does not fail; no claim is owed.
- `ci_predict.py`: 17 unpinned sites, a warning; the body lists them.
- Architecture score: dS +0.0000 NULL, as the body says.
- `tests/closures.json` already lists the modules the new checks read.

Suites: at the head, `features`, `features_inputs`, `features_surface`, `finite_boundary`, `entities`, `doc_claims`, `config_flow_steps`, `class_ratchet`, `typing_ruler` and `structure` exit 0. On the merged tree `features`, `features_inputs`, `finite_boundary`, `entities`, `doc_claims`, `typing_ruler` and `structure` exit 0 and `class_ratchet` exits 1. The mutation table was not run.

## Notes

Note: overlapping-loads: `_Reads.latest` keeps the last read only. When two store objects load one key and the later lands first, a save completes while the earlier still runs (my probe; also so at the base). No production path I found loses a document by it: of the stores built per call, only the scenario offer can load twice at once, and the extra read saves nothing. The `_Reads` docstring claims the wider rule.
Carry: dismissed: no harmful production path

Note: items-not-built: D10-s1-04's `register_backfill_runtime` is gone at handoff/r12-fix-config-validation b7adcdb3, as the body says, and present here. D10-s1-01 waits for tvofi's ruling. D10-s1-02 and D12-s2-02 have no text on the finding-texts ref. The body states all four and routes none.
Carry: dismissed: stated in body, for the orchestrator to route

Note: flag-count: D1-s2-73 counts eight flags and the loader check drives seven, as the body says. The other check drives every flag field `store.DOMAINS` declares, 32 on this check's count at the head, so the eighth is covered if it is declared.
Carry: dismissed: covered by table

RESULT merged_p7_seams=32 recorded=31 main_alone=31
RESULT scopes_head=ok scopes_base=FAIL s2_units=4333 cap=4500
RESULT plumbing_answers_lost_base=1440 plumbing_answers_lost_head=0 cases=2160
