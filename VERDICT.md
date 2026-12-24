Fix review: merge 3fc2b8a5ddc7066781cf9c03592201ec33379dec

bus-nonce: 933f1a747ade7ca0643672733b61659a

pending-ci: gate

This head is 7174152c with #4908's head da253ec1 merged in. That merge is exactly git's automatic one and adds 17 mutation pins, one file each; every pinned line stands in the source here, and this pull request changes neither of the two files they name. No other byte differs from 7174152c, so what follows holds.

7174152c follows aed63bc0, which I had reviewed, with one commit: a helper in `tests/entities.py` is renamed from `_settled` to `_cap_settled`, all four uses, so that `tests/closure.py no-copies` passes. I ran that check: it refuses aed63bc0 and passes at 7174152c. My verdict at aed63bc0 did not run it. No production line changed.

Reviewed as a delta from ab8602d7, which I had blocked: the merge of 1a9285d3, the repair of the switch-on pass, and the repair of what the first version of that repair (58f630b4) broke.

The three probes in `ev/`, the finder harnesses and the class counts were run again at ffc0f509, which this head follows with one check in `tests/features_actuation.py`, one ledger row and the rename, no production code: every figure below holds here, and the probes print the same text as at ee94e77f. Since 4c93bfbb the changes are docstrings, one passage of `docs/configuration.md`, the module one import names (at fb6a588c it was one type error over the record; the type census with the pinned checker was clean at ee94e77f), and `hold`: the switched-on case and the taken-write case now stand in `_send_again` and `_note_taken`. Read whole, `hold` does what it did, and a new check pins the grace at 19 and 20 s.

## The blocking finding of ab8602d7 is cured

Pump's own set-point 45, off number 25, plan 38, the entity leaving the off number 0, 3 or 25 s after the switch-on; real coordinator class on the stub (`ev/`).

| Case | ab8602d7 | this head |
|---|---|---|
| nothing armed, write taken | baseline 25 at 3 and 25 s | 45 |
| the same, indoor set-point (own 21, off 16) | 16 | 21 |
| 40 armed, the pump drops the first write | reads 45 after 3 min, repair raised | 38 sent again within a minute, no repair, baseline 40 |
| the same two across a restart with the pump off, or with the switch unavailable at boot | 25; 45 left | 45; 38 held |
| set-point unavailable or unknown at switch-on | not captured | not captured |

An unavailable or unknown switch captures no baseline and counts no miss, as ruled; without a configured switch the first reading is the baseline, as before (the branch's own check, read, not run by me).

## A regression found in 58f630b4, repaired here

A write sent in the pump's first 45 s left the reading before it unknown, so a person's first edit after a switch-on was not kept for Off.

| A person sets 47 five minutes after the switch-on | main 29be5a78 | 58f630b4 | this head |
|---|---|---|---|
| 40 armed, write taken | 47 | 40 | 47 |
| 45 just captured, write taken | 47 | 45 | 47 |
| indoor, 22 set, nothing armed before | 22 | 21 | 22 |

Nulls: a dropped switch-on write is still not taken for an edit, and nothing is adopted after a restart until a write goes out (the branch's own check, read).

## Finder harnesses and class counts

| | 1a9285d3 | this head |
|---|---|---|
| `m3_minrun_resolve.py` modbus_tank_asked_s | 325 | 0 |
| `m3_tail.py` late, null_late | 2, 0 | 0, 0 |
| `m3_switch_on_order.py`, every arm | up to 60 s | 0 |
| `b9_dhw_lease.py` max_dhw_only_min | 173 | 91 |
| `entB_block_space_gate.py`, clock frozen | 1, null 1 | 0, null 1 |
| n_step_grid, stale step, p11 | 1, 26, 19 | 0, 26, 19 |

## Merge

`boost.py` `persist_room_source` keeps this branch's `if await save_held(...)` and calls the renamed `room_source_store`; the check's stub follows the rename. Structure budgets only go down. No claim or version file is touched.

## Notes

- Note: a set-point entity that updates more slowly than 45 s after the switch-on can still have its off number captured. The constant's comment names the 30 s poll it is built on. Carry: dismissed: the bound is stated, and a longer wait would hold every first write longer.
- Note: not run by me: tests/entities.py, tests/features*.py, the mutation sites, stress and the full gate. Carry: dismissed: owed by the gate, see `pending-ci`.
- Note: the body of #4914 was read at this head. It names it, says how it follows 7174152c, and gives the base 1a9285d3 and where each figure was measured. The 17 unpinned sites it lists are pinned here. Carry: dismissed: nothing owed.
