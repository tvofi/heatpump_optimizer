# Design note: R11-CARRY-TOOLCHAIN

Base `180261f94a3212996580a1c5b39755ccaf406769` (= origin/main). Predecessor R11-CARRY-MERGE-TRAIN merged at
146d8b114f (#4029), an ancestor of the base, so the code is read at the base; no predecessor handoff head is
open. Parent design: `design: R11-PRE-TOOLCHAIN-PIN` at a37706d599 (sections 2-5 bind unchanged except as stated
here). No finder harness: owner ruling 2026-11-13 card P1 and the carries' own measurements, re-run below.

**Round 2 answer to verdict 5c50916b08 (`revise d929021041 architecture-unsound`).** Point 1, accepted in full:
part D (ii) no longer sends every role to a BLOCKED note on handoff-wip. The stop channel is per role, the table
of design/R11-PRE-STANDING-SCRIPTS at 375ce7ff3f section 2 "Prompt text" (its round-2 answer to verdict
c51f65059e), re-pinned at this base in section 3 D (ii); its consumers (the design routes) are in part D's scope
and section 6 holds one null per role. That table did not land with #3651 (part 1 only); its part 2 reached this
group as carries 9-19. Notes answered: carry 12's arm keys on the new sentence (section 1, D (iv)); carry 14 is
owed with its number (section 1); the part block's grammar is D (v), and this note carries one (section 2); part
A keeps `STALE_RE` matching (section 3 A).

## 1. Re-measured at the base (each carry built, owed or dismissed)

| carry | at the base | disposition |
|---|---|---|
| 0 train/relay far behind | `train.sh:68` `checkout_fresh` and `remerge_main.sh:45` `tools_fresh` refuse via `pr_tools_fresh` (behind origin/main > 0); `tick_loop.sh:126` `fresh_check` skips the relay above `HPO_TICK_STALE_BOUND`; `cloud_relay.sh` `pass` (`:1012`) checks nothing, so a relay launched as `cloud_relay.sh pass --loop` runs from any age | relay half owed (part A); train half built, repointed in part A |
| 1 p1 remainder | `toolchain.py` behind/promote, beat row `toolchain-promote` and prune guard built; no site reads the ref (`git grep -n toolchain -- tools/audit/seat ':!*toolchain*'` names only `beat_jobs.py`, `prune_refs.py`); no `mirror` in `merge_train.py`; `merge_pr.sh:65-80` still compares blobs; `cancel_superseded.py main` has no beat row (`cancel-sweep` runs `sweep`) | part A |
| 1 p2 | `tools/ci/gate.py:333` `status` built; `scorecard.py` prints no product/machinery pair per window; `stamp.py` `tests_gate` reads no PRODUCT, no check flag | part B |
| 2 kernels | pin `CORETYPE=Haswell` (`cloud-setup.sh:67`); `--kernels` built (`:124`). `r11_honest_starts_runs.py kernels` at the base still prints failed blocks across SkylakeX/Haswell/Sandybridge/Nehalem | pin kept (one kernel per seat is not CI's draw; no pin reproduces CI); owed: the rendered fixer/reviewer text names `cloud-setup.sh --kernels` for a diff under `custom_components/` (part D) |
| 3 init + who pushes | `toolchain/stable` exists on origin (9a64ccb87e, an ancestor of the base) and is promoted by the beat; branch API: `protected: false`, no ruleset | init: dismissed, done. **decision: owner**: who may push `toolchain/stable` and whether a ruleset holds it fast-forward-only |
| 4 replay_draws | `replay_draws.py:62` `gh api <path>`; this seat's gh 2.89 has no `--allow-escape-sequences` (`gh api --help`) | part E, feature-detected |
| 5-8 fold arm | 6: built (`cloud_relay.sh:946` `fold_superseded`, self-test refs cf-n..cf-q). 7: reproduces (`:978` sed anchored at column 0). 8: reproduces (`body_push.sh:199` `keep_refused` writes BODY.md and RESUME.md only). RCA file R10-RCA-FIXER-NOBODY-STALL absent from `dev/audit/rca/` | part C; 6 dismissed as built |
| 9-19 dispatch | 11, 13 reproduce (`cloud_dispatch.py:240` "as your result", `:382` "in your result"; no `PREPR_SKIP_CLOSURES`; `:340-343` stops on every refusal). 12: fixer text (`:327-328`) has no rule against ending the turn on a background wait; the reviewer's `:319-320` already says "never end your turn while a background poll runs" (asserted `:1624`), so the arm keys on the new foreground-wait sentence in both, never on that one. 10/19: `part_split` `:541` cuts by carry index. 15-07: re-measure on a six-carry fixture and dismiss if `--part 2 --topic t` renders. 15-08, 15-09: reproduce (`PART_CARRIES` `:536`; `:778` refuses a design seat below L). 14: reproduces: `pending_carries` (`roster_lib.py:750`) drops only landed carries, so this payload briefed all 20 (`grep -c '^Carry [0-9]*:'` on PROMPT.md at b7685a3afc) though 2 (6, 18) are on main at the base, per this table | part D; 14 owed, built by the block's `dismissed` row (D (v)) |
| 16 workflow pipeline | design input; no ledger price exists in tree | refused here, **decision: owner** (Workflow runs need the owner's opt-in per run; nothing to build until priced on the R11-PRE-TOKEN-LEDGER ledger, merged #3948) |
| 17 dispatch scripts | under `$HPO_STATE_DIR/s14/seat/`, out of tree; unreadable from a cloud seat | its three written traps become self-test arms of whichever file fires a dispatch (part D locates by `git grep -n reviewed-head -- tools/audit/seat`); the scripts themselves: dismissed, the traps are the specification |
| 18 bound, liveness | `WAIT_LINE` (`cloud_dispatch.py:136`) is 240 s; no run-log reader in tree | bound: dismissed, built as `WAIT_LINE`; liveness: dismissed, the run log is the orchestrator harness's API, no in-tree caller |

Figures with no in-tree enumerator (carry 8's 65/6 fold lines, carry 12's re-fire count) are not re-measured
here: the tick-loop log and dispatch ledger live on the orchestrator host.

## 2. Owning seams and parts (one owner per part; no part needs two)

| part | owner | callers only | carries |
|---|---|---|---|
| A | `tools/audit/seat/toolchain.py` (behind, bound) and `merge_train.py` (main mirror, [R3] of a37706d599) | `pr_args.sh` `pr_tools_fresh`, `beatd.py` `fresh`, `tick_loop.sh` `fresh_check`, `cloud_relay.sh` `tools_level` and `pass`, `orchestrator_tick.py:2001`, `train.sh`, `remerge_main.sh`, `merge_pr.sh`, `beatd.jobs.json` | 0, 1 (p1); 3 owner-held |
| B | `tools/ci/gate.py` `status` (built) | `scorecard.py`, `tools/release/stamp.py` | 1 (p2) |
| C | `body_push.sh` `keep_refused` (writer) | `cloud_relay.sh` `carry_fold_arm` (reader) | 5, 7, 8 (6 built) |
| D-cut | `cloud_dispatch.py` `part_line`, `PART_CARRIES` and the role gate | none | 10, 14, 15, 17, 19 |
| D-stop | `cloud_dispatch.py` `_prompt`; the design routes (`:778-790`) read the design-role stop lines | `bus.sh` push verbs (unchanged) | 2 residue, 9, 11, 12, 13 |
| E | `replay_draws.py` | none | 4 |

The part block D (v) reads (this note's own; `cloud_dispatch.py` reads it once D-cut merges):

```parts
p1 D-cut: 10 14 15 17 19
p2 D-stop: 2 9 11 12 13
p3 A: 0 1
p4 B: 1
p5 C: 5 7 8
p6 E: 4
dismissed: 6 18
owner: 3 16
```

Serial: D-cut first, dispatched with its five carries named by the orchestrator (the index cut would name 0-4);
every later part by the block. D-stop after D-cut (same file). A after R11-CARRY-MERGE-TRAIN (merged); B after A
(stamp's check flag is promote's reader); C independent of A; C rebases on R11-CARRY-RELAY-P12 / R11-CARRY-TICK-OWED if either lands first (`cloud_relay.sh`).
Hot: `merge_train.py`, `merge_pr.sh`, `cloud_relay.sh`, `cloud_dispatch.py`.

## 3. Shape

**A. One freshness rule.** `toolchain.py behind --dir <checkout> --bound N` exits 1 with
`STALE CHECKOUT <head> behind toolchain/stable <ref> by <n> commit(s) touching SEAT_PATHS` when n > N, else 0;
`HPO_ALLOW_STALE_TOOLS` keeps its meaning (a NOTICE, exit 0). The launcher's line keeps the prefix
`<name>: REFUSE: STALE CHECKOUT <hex> behind ` that `open_driver.py:102` `STALE_RE` matches; only the text after
`behind ` changes, and `open_driver_selftest.py:325`'s fixture line moves to the new wording. The acting launchers (`pr_tools_fresh`, so
`open_pr.sh`, `update_pr.sh`, `train.sh`, `remerge_main.sh`; `merge_pr.sh`; `cloud_relay.sh pass`) call it with
N = 0. A checkout ahead of the ref (at main) counts 0, so main moving no longer stales a seat; only a
promotion does, at most every ten minutes and only on MACHINERY green. `tick_loop.sh` keeps its restart logic and
`HPO_TICK_STALE_BOUND` over `behind --all`; its `CODE_PATHS` and `beatd.py` `SEAT_PATHS` are deleted for
`toolchain.SEAT_PATHS`. `cloud_relay.sh pass` checks once per pass before `probe_arm`; stale prints one
`RELAY-STALE` line and runs no acting arm, never exits a `--loop` (tick_loop's restart, or the operator, moves the
checkout). `tools_level` checks out `origin/toolchain/stable`, not origin/main. An absent ref refuses with the
`--init` command (invariant iii).

**A. Main mirror.** As a37706d599 section 2 [R3] and notes dr14-dr16: a detached worktree under the train's state
directory, moved to the origin/main sha fetched in the call; `_outside_gate` (`merge_train.py:1345`, today
`ROOT / OUTSIDE_PATH`) loads from it, cached by mirror sha; `outside_is_mains` (`:2825`) becomes "the mirror is
at the fetched sha", an unmovable mirror is a Stop; `merge_pr.sh` takes the root from one train verb and its
comparison (`:65-80`) is deleted. `cancel_superseded.py main` gets a beat row beside `cancel-sweep`.

```
merge -> main run -> gate.status -> PRODUCT (stamp rule 2, scorecard) / MACHINERY (promote)
promote -> toolchain/stable -> behind --bound 0 <- open/update_pr, train, remerge, merge_pr, relay pass
                                behind --all     <- tick_loop restart, beatd STALE-CODE, orchestrator_tick:2001
train, merge_pr -> fetch origin/main -> main mirror -> outside.py (main's tree)
```

**B.** As a37706d599 section 2 "Status": `scorecard.py` prints the product and machinery shares over A's window
by `gate.status` per cached run; stamp rule 2 reads PRODUCT; a check flag prints the pair at a sha and writes
nothing. Policy sentences go to the owner's review.

**C. The refusal record.** `keep_refused` adds a REFUSAL file to the kept-body tree: the refusing step's output
verbatim and its exit code on the last line. The body_push refusal sites pass that text to `keep_refused`
(today it takes none). `carry_fold_arm` reads the kinds from `<bsha>:REFUSAL` when a kept body exists; a kept
body without one is a single `kept body predates REFUSAL: fold by hand` level line, never parsed. With no kept
body, the BLOCKED.md read stays only for the level line and `owed_red_text`, with the sed widened to
`^[[:space:]]*body_push: REFUSED` (carry 7) and nothing else. It never folds from BLOCKED.md.
The RCA file is written from the orchestrator's root-cause result. A seat without it pushes BLOCKED with a
`Question:` line and does not invent the file.

**D. The render.** Pins at the base. (i) The fixer text (`:340-343`) repairs any body_push refusal but
CARRY-LANDED (exit 4) in the seat, re-running `body_push.sh` until `handoff-body/<topic>` names its code tip;
CARRY-LANDED or one it cannot repair from the body goes to its stop channel. (ii) **Stop channels, per role**
(375ce7ff3f's table, re-pinned). The shared lines name no ref: the setup REFUSE (`:240`) reads "stop by your role's
stop channel, stated below"; the tail (`:381-382`) reads "never work around a hook or a refusal; stop by your role's
stop channel". Invariant K6 (375ce7ff3f): a role's stop goes only to a ref that role may already push, in a
grammar that ref's reader already parses or refuses; no role's text names another role's ref.

| role | stop channel | reader at the base | change |
|---|---|---|---|
| fixer | BLOCKED.md on handoff-wip/<topic>, code or no code, holding the refusing command and its last lines (`:335-336` widens from "a question" to every stop) | `cloud_relay.sh` fold arm | text only |
| reviewer | `Fix review: blocked <head> seat-refused: <line>` on its probe ref (`:318-322`) | `bus.sh:189`, the relay | none |
| designer | a design.md whose line 1 is `Design blocked: <the refusing line>`, by `bus.sh push-design` (`:2668-2674` admits any non-empty note) | `design_approved` (`:656-667`) already refuses the fixer on it | the design-reviewer route (`:780-783`) refuses a tip whose line 1 is that form: "the designer stopped: re-dispatch the designer" |
| design reviewer | `Design review: revise <design> seat-refused` by `push-design-verdict` (`:2681` grammar admits it) | `:785-790`, `round_context` (`:620`) | a seat-refused verdict is not a round: the designer route refuses on it ("re-dispatch the design reviewer"), and the count (`:790`, `rev-list --count`) excludes commits whose subject ends ` seat-refused` (the subject carries line 1) |
| probe | its result body by `body_push.sh` (`:375-377`), holding the refusing command and its last lines | the relay's handoff-body read | one sentence |

The designer's line holds neither `BLOCKED.md` nor `WIP_NS`, so the nulls at `:1654-1656` and `:1660` hold
unedited; the null at `:1633-1635` is re-keyed from the bare token `seat-refused` to `Fix review: blocked`, since
the design reviewer's grammar now carries the token. (iii) Fixer: PREPR_SKIP_CLOSURES rule with a Friction line.
(iv) Fixer and reviewer: a new sentence: wait in the foreground, bounded, never end a turn on a wait handed to a
background task or subagent (`:241-242` reworded: heavy work may still run in the background). (v) **Part
block.** `part_line` (`:558`), given `--part k` and an approved design (`design_approved` non-empty), reads the
first fenced block with info string `parts` in `design.md` at that tip. Grammar, one entry per line:
`p<k> <label>: <idx> <idx> ...`, k = 1..n consecutive; `dismissed: <idx> ...` (built on main or dismissed with a
number in the note); `owner: <idx> ...` (held on an owner decision). A carry may sit in several parts; every
pending index must sit in at least one row, else Refusal naming the unplaced ones. The line renders "Part k of n
(<label>): build carries <idx>; on main or dismissed, answer none: <dismissed>; owner-held: <owner>". No block,
or no approved design: the index cut as now. (vi) PART_CARRIES weighs a carry a roster `kind: text` marks at one
fifth; carries owing their own proof keep five. (vii) `--design-requested <ref>` admits a design role on size M
when the ref holds a BLOCKED.md naming a design departure (the refusal at `:778-779`; `needs_design` unchanged).
(viii) The fixer and reviewer text names `cloud-setup.sh --kernels <command>` for a diff under `custom_components/`.

**E.** `replay_draws.py` adds `--allow-escape-sequences` when `gh api --help` lists it, once per process.

## 4. Alternatives

- **A: keep origin/main as the reference and give it a bound > 0.** A bound over a moving main refuses by merge
  rate, not by fitness: `git rev-list --count 9a64ccb87e..180261f94a -- tools/audit/seat tools/pr
  tools/audit/carry_audit.py` counts 4 seat-path commits in the 19 since the ref. It also leaves the promote row
  with no reader.
- **A: put the freshness check into `tick_loop` only.** That does not cover a relay launched alone (carry 0),
  which is the case that got here.
- **C: widen only the BLOCKED reader (P611 arm 1).** The seat's prose stays the input; arm 3 supersedes it, as the
  carry says.
- **D: cut parts by a roster field.** That is a second copy of the design's table. The approved note is the one
  source, and the render reads it at `design/<group>`.
- **D (ii): one stop ref for every role** (round 1: handoff-wip/<topic>; or a new stop/<topic> family). Lost: for
  the design roles <topic> is the group's, so the first writes onto the fixer's step ref against "You may push
  only to that ref" (`:353`, `:368`); a new family needs a new push licence in four bodies, a new bus verb and a
  new reader, where each role's own ref already has all three.

## 5. Sibling sites

The enumerators are as in a37706d599 section 3, re-run at the base. Pins moved: `pr_args.sh:192`,
`beatd.py:420-458`, `:601`, `tick_loop.sh:120-136`, `cloud_relay.sh:567-581`, `orchestrator_tick.py:2001`,
`train.sh:68`, `remerge_main.sh:45`, `merge_pr.sh:65-80`, `:144`, `:148`, `merge_train.py:1338`, `:1345`,
`:2784`, `:2825`. Dismissed as there: `orchestrator_tick.py:1378` and `:2306`, which read pull-request heads and
the handover. Part D-stop: `git grep -n "your result" -- tools/audit/seat/cloud_dispatch.py` (`:240`, `:382`
change; `:375` keeps the probe's result channel, so the probe render is not byte-unchanged: it carries `:240` and
the tail); `git grep -n -E "seat-refused|BLOCKED.md|WIP_NS" -- tools/audit/seat/cloud_dispatch.py`: every
self-test null over a stop token (`:1633-1635`, `:1654-1656`, `:1660`) kept or re-keyed as D (ii) says. Part
D-cut: `git grep -n -E "part_line|part_split|PART_CARRIES" -- tools/audit/seat` (callers of the cut).

## 6. Evidence plan

| part | failing test first | null control | mutation target |
|---|---|---|---|
| A | toolchain self-test: checkout at ref~1 over a seat path refused by `behind --bound 0`. `cloud_relay.sh --self-test`: a stale pass prints RELAY-STALE and runs no arm | checkout at the ref, and one at main ahead of it, both accepted. N = bound accepted, N = bound + 1 refused (the brief's control) | `n > N` to `n >= N`; the relay check removed; `tools_level` back to origin/main |
| A mirror | as a37706d599 section 5 [R3] rows | unmovable mirror Stops | `_outside_gate` loading ROOT |
| B | as a37706d599 section 5 | as there | as there |
| C | relay self-test: a kept body whose REFUSAL names CARRY-LANDED alone folds even with prose or indented BLOCKED.md. An indented line with no kept body is read for the level | the stub body_push refusal reaches the arm with REFUSAL and is missed without it. A REFUSAL naming CARRY-LANDED plus a second kind folds nothing | the REFUSAL write in `keep_refused`; the `[[:space:]]*` |
| D-cut | self-test: a fixture design tip with this note's `parts` block renders "Part 3 of 6 (A): build carries 0 1" for `--part 3`; an unplaced pending index refuses; (vi), (vii) and the carry 17 traps as arms | no block, or an unapproved tip: the index cut, byte-identical to the base | the block read; the unplaced check |
| D-stop | render self-test: no role's text says "your result" but the probe's body; fixer text names in-seat repair, PREPR_SKIP_CLOSURES and the foreground sentence; reviewer text the foreground sentence (keyed on the new sentence, not `:320`); the design-reviewer route refuses a `Design blocked:` tip; the designer route refuses on a seat-refused verdict, and the round count skips it | one null per role: fixer: `BLOCKED.md` only in the fixer; reviewer: its `:318-322` push unchanged; designer: no `BLOCKED.md`, no `WIP_NS`; design reviewer: a `revise <sha> architecture-unsound` still counts as a round; probe: `body_push.sh` still its only output | each role's sentence; the `Design blocked:` match; the ` seat-refused` subject filter |
| E | a fake gh listing the flag gets it; a fake without the flag does not | gh 2.89 unchanged | the feature probe |

No golden moves, and neither claim file is touched.

## Notes for the fixer

- A new tracked file (the RCA, any fixture) needs a closure or a `tests/closure.py` INERT entry. Carry: R11-CARRY-TOOLCHAIN
- `orchestrator_tick.py:2001` moved since dr12's `:1846`; re-anchor after R11-PRE-STANDING-SCRIPTS parts. Carry: R11-CARRY-TOOLCHAIN
- decision: owner: who may push `refs/heads/toolchain/stable`, and whether a ruleset holds it fast-forward-only (carry 3); and carry 16 (PC-1113-06), refused pending a price on R11-PRE-TOKEN-LEDGER's ledger. Under `design-review.md` no fixer dispatches before the carry 3 ruling is quoted on the verdict. Carry: R11-CARRY-TOOLCHAIN

Tokens: not reported by the harness.
