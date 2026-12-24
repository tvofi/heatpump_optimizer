# Architecture score study, seat S3: games and robustness

Code read: main at `d38f3c78617cb8970231010a68a910e42bffddb5` (PIN), scored by the scorer of the same commit. Other study seats' work was not read. The published evidence set (`a8b005fd`) was read for its 312 merge rows only; the held-out rows were not sought.

## What I found

1. **The score can be bought.** Eight edits that improve nothing together read **dS +19.26, IMPROVES, no rise**. The round's target is +22.7; the prototype of M2, the largest planned move, reads +0.16.
2. **The largest game is a type annotation.** Writing `x: Any = e` for `x = e` in one copy of each copied pair lowers `duplication_copies` from 6 to 2 and earns +10.91. All of M3, seven real de-duplications, earned +12.02.
3. **Weights hardly matter today; the form and the gate do.** Halving or doubling any weight changes no move's sign and leaves the order almost as it was. Weights dealt at random to the arms give a median rank agreement of 0.91 with today's order.
4. **Nine of the 17 weighted arms read 0 at PIN**, among them four of the five with a cost behind their weight. They can warn, but no move can earn from them. (The corrected counters of #4862 read `shared_inplace_writes` as 2, so there it is live again.)
5. **`coord_footprint` does nearly all the stopping.** Of 39 merges with a rise, it is the only risen arm in 33. Over all 312 merges read it fell by 148 net.
6. **Three small counters close the clone and literal games and most of the footprint game.** All 22 readings of planned and finished moves keep their dS within 0.0002.

## 1. Paying games: the arm falls, the code is no better

Each edit was applied to PIN and scored whole. "Closed" is the reading with `scripts/three_counters.patch`.

| arm | PIN | the edit | after | dS | closed |
|---|---|---|---|---|---|
| duplication_copies | 6 | annotate the locals of one copy | 2 | +10.91 | 0.00 |
| literal_clone_copies | 92 | spell one value `(v or v)` in each further copy | 10 | +3.08 | -0.06 |
| private_cross_module | 6 | rename three private functions to public | 0 | +2.81 | open |
| layer_violations | 2 | the two pure modules import Home Assistant and `assert` the name | 0 | +1.58 | open |
| params_over_10 | 7 | two signatures take their tail through `**more` | 5 | +0.42 | open |
| coord_footprint | 2509 | wrap functions handed the coordinator in a class, as static methods | 2053 | +0.29 | +0.02 |
| card_clone_copies | 100 | `if (7001) {}` between the statements of copies | 92 | +0.12 | open |
| coordinator_multiassigned_attrs | 99 | `self._x = v` becomes `self._put_x(v)` | 96 | +0.05 | open |
| all eight | | | | **+19.26** | +4.93, one arm rises |

The all-eight total is not the sum: the edits touch each other's sites.

- **The gamed tree behaves the same in every check that finished on both trees:** ten Python test scripts (among them model 468 checks, surface 870, actuation 214, inputs 186, block duty 285) and the card's 1997 checks all pass, with equal counts. `features_plan.py` had not finished on either tree; both showed the same 245 passes and no failure when stopped.
- **Other checks stop part of it.** `tests/structure.py` refuses the clone game through a different row (`in_function_copies` 8 against 7), though its own duplicate count reads the annotation as a gain, 2 to 0. It also refuses the literal game (complexity rows). It passes the private, layer and card games. The setter and static-method games need seam-map entries, which a seat would write. `tests/arch_score_head.py` notices the `**more` game.
- **Two games failed as first written, stopped by another arm:** all setters (-16.07, `shared_inplace_writes` 0 to 7) and all static methods (-4.46, `coordinator_private_reach` 0 to 28). The table shows the narrower versions that pass.
- **Null controls.** A comment in every file and one added blank line both read 0.0000. The same annotation in 40 functions without a copy (`null_dup`) leaves `duplication_copies` at 6, so the gain comes from the copies. **That control also exposed a fault:** it raises `shared_inplace_writes` 0 to 2 and `coord_footprint` by 12, dS -8.63, for annotations that change nothing at run time.

## 2. Hiding games: the harm is added, the arm stays still

For each arm I planted the plain spelling (it must rise, and each did) and one evasion.

| arm | evasion that is not seen | with #4862 |
|---|---|---|
| hub_solve_writes, reflective_writes | `vars(hub).update(field=..)` in the solve | open |
| shared_inplace_writes | the shared object is a module-level dict | arm still blind; `unread_private_globals` rises |
| untyped_payload_keys | the key is declared as a bare `dict` | open |
| coordinator_private_reach | `vars(coord)["_x"]` | open |
| import_cycle_modules | `import_module(f".{'store'}", ..)` | open |
| dead_members, public_unused | two dead functions that call each other | open |
| computed_attr_access | `operator.attrgetter(name)(obj)` | open |
| card_dead_definitions | the dead function shares a name with something used | open |
| unused_boundary_imports | `assert homeassistant` | open; `layer_violations` rises when the module was pure |
| shape_copies | swap the two terms of a sum | not run |
| card_rule_copies | `[null, undefined, 'none'].includes(x)` | not run |
| family_splits | the split is in a language other than English or Swedish | **closed** |
| unread_private_globals | `_X = _X` | **closed** |

Six of these evasions sit in the coordinator or are handed it, and there they still raise `coord_footprint` by one, as any new statement does. **That is an argument for keeping its gate** (section 4). `family_orphan_overrides` was not attacked.

## 3. One fault charged more than once

- **Planted single faults:** a dead public function is charged by `dead_members` and `public_unused` (-2.00); an unread private constant by `dead_members` and `unread_private_globals`; one `setattr` on a hub by `hub_solve_writes` and `reflective_writes`; one import that closes a cycle by `import_cycle_modules` (0 to 20) and `layer_violations` (2 to 63), -8.81 for one line; a copied card function by `card_clone_copies` and `card_rule_copies`.
- **In 312 merges**, three pairs fall together more often than 2000 column shuffles allow, after correction for 45 pairs: `duplication_copies` with `shape_copies` (5 merges), `coord_footprint` with `coordinator_multiassigned_attrs` (7), `shared_inplace_writes` with `coordinator_multiassigned_attrs` (3). These are small counts. No pair of arms rises together often enough to test.

## 4. Robustness

**What one instance is worth at PIN.** One duplicate copy is worth 1.99, one coordinator statement 0.0006, one multi-writer attribute 0.0145. To earn what one copy earns, the footprint would have to fall by three quarters, from 2509 to about 630. M2 removes 101 statements and 7 multi-writer attributes for +0.16, read against the base its patches apply to (`fb6a588c`, not PIN).

**Forms**, on the moves counted once each. "Share" is the largest arm's part of all movement; the plan's spread rule caps it at 40%.

| form | rank agreement | share | one copy | clone game | static-method game (the one that passes) |
|---|---|---|---|---|---|
| log2, +1 (today) | 1.00 | 90% (copies) | 1.99 | +10.91 | +0.29 |
| **log2, +10** | 0.98 | 81% (copies) | 0.83 | +3.71 | +0.29 |
| square root | 0.93 | 70% (copies) | 1.91 | +9.24 | +4.78 |
| linear | 0.72 | 48% (footprint) | 0.89 | +3.57 | +45.60 |

No form meets the 40% cap. Linear and square-root forms make the footprint games pay far more.

**The footprint gate.** 34 merges raised it, by 163 statements in all; 60 lowered it, by 311. A tolerance of 3 statements would have stopped 17 merges instead of 39 and let 35 statements through; no footprint gate would have stopped 6. In rounds 11 and 12 I read every review comment line that weighs the score (35 lines, 182 pull requests). None says a footprint rise made the code worse; several accept one as sound. The one `metric-gamed` block that names the score (#4175) was for a missed payment. The search is by keyword, so other wordings are missed.

**Open pull requests:** #4909, #4910 and #4915 read a positive dS and are inadmissible only through 4 to 6 footprint statements.

## 5. Proposed table

`TABLE-FINAL.json` holds all 24 arms. **Form:** `w * log2((before + 10) / (after + 10))`.

| arms | weight | rule |
|---|---|---|
| duplication_copies | 8.93, undecided here | gate; the annotation counter goes in first |
| literal_clone_copies | 1.0 | gate; the `v or v` counter goes in first |
| coord_footprint | 1.0 | **weigh, do not gate**; the static-method counter goes in first |
| multi-assigned attributes, params_over_10, card_clone_copies | 1.0 | as today |
| layer_violations, private_cross_module | 1.0 | as today; a rename or a changed layer needs a reviewer's reading |
| hub, shared, untyped keys, family_splits | 5.44, 5.44, 6.90, 5.47 | as today, marked "guard": outside the spread rule and any target while they read 0 |
| dead_members, private reach, cycles, card_dead | 1.0 | as today, "guard" |
| public_unused | 0 | gate-only, because `dead_members` charges the same fault |
| the seven tripwires | 0 | as today |

**What it does.** Today's score and this table both classify 27 of 45 corpus commits as labelled (shuffled labels: median 18, 95% at 23). **So the corpus gives no reason to prefer it.** Merges stopped by a rise go from 39 to 6. All eight games together pay +7.62 instead of +19.26, before any counter. M3 reads +5.09 and M2 +0.16.

**What it costs.** A target of +22.7 means nothing under the new form and must be stated again. The number 10 was picked, not fitted. My evidence is about games, not defect cost, so where a cost study finds a weight, that weight should win.

**Strongest argument against.** Without its gate, the footprint no longer flags the hidden writes of section 2. If the judge gives that more weight, a tolerance of 3 is the middle way.

**The planned moves.** M2 and M3 rank as above. M4 (ten literals, +0.16) and M5 (card copies 100 to 60, +0.73) are the plan's aims, not measurements; no prototype exists.

## 6. What would prove this wrong

- A clone or literal game closed by the patch while a real de-duplication changes its dS: `scripts/moves.py` with the patched scorer.
- A gamed tree failing a behaviour test that PIN passes: `scripts/behaviour.sh`.
- Held-out merges in which the footprint rises were later the cause of defects. That would refute removing the gate.
- Held-out merges on which the +10 form orders changes worse than today's.

## Limits

- One evasion per arm was tried, the cheapest I found. "Open" means at least one works.
- `params_bag` changes two of the seven signatures, the keyword-only ones.
- The three counters are prototypes with no red-team cases of their own, and were not run over the corpus. The static-method counter raises PIN's footprint from 2509 to 2517.
- An early reading of "17 copies, not 6" was a fault in my first counter, which counted an annotation's own nodes in the window size. It is corrected: both read 6 (`data/hidden_copies.txt`).

## Run it

    git worktree add pin d38f3c78617cb8970231010a68a910e42bffddb5
    python3 scripts/games.py pin out.json                      # all games; --only NAME,.. or --dry
    git worktree add patched d38f3c78617cb8970231010a68a910e42bffddb5 && git -C patched apply three_counters.patch
    python3 scripts/games.py pin out.json --scorer patched     # the same under the three counters
    python3 scripts/moves.py REPO pin moves data/open_prs.txt out.json
    python3 scripts/analyse.py merges.jsonl data/moves.json data/games.json pin
    python3 scripts/s3_table.py pin merges.jsonl data/moves.json data/games.json TABLE-FINAL.json
    python3 scripts/rises.py OWNER/REPO 2026-11-25 out.json; python3 scripts/reviews.py merges.jsonl OWNER/REPO out.json

`merges.jsonl` is the evidence set's `data/merges.jsonl` at `a8b005fd`. `moves/` holds the prototypes' patches as their branches publish them.
