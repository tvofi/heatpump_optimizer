R11-CARRY-TOOLCHAIN part 1, the design's D-cut (orchestrator ruling at design-verdict/r11-carry-toolchain c33c356248: part 1 = carries 10 14 15 17 19). `cloud_dispatch.py` cuts a designed group's parts by its approved design's `parts` block (design note at 19ccdd8060, section 3 D (v)) instead of by carry index; `part_line`'s index cut stays the fallback when no block or no approved design exists. `review_packet.py`'s `part_carries` and `cloud_dispatch.inherit_part` read the labelled line, so the handoff's brief-carries step and a repair re-dispatch scope to the block's row. `--design-requested <ref>` admits a design seat below L when the ref's BLOCKED.md opens a line `Design departure:` (D (vii), PC-1113-09).

Carries of this part:
- carry 10 (part-cut contradiction, R11-PRE-TOOLCHAIN-PIN item 690cba76): built. `--part k` on an approved design renders the block's row, and the design line says the part line is read from the block (the "cut by carry index" sentence remains only on the index fallback).
- carry 19 (part-cut contradiction, R11-PRE-STANDING-SCRIPTS item 00d4b808): built by the same block read; R11-PRE-STANDING-SCRIPTS' design can now carry its own part table.
- carry 14 (only arms not on main are briefed): built as the design says, by the block's `dismissed:` set, which the part line names "on main or dismissed, answer none". The roster carries stay in the brief: `pending_carries` cannot know a carry is on main, the design note does.
- carry 15: PC-1113-07 dismissed: `--group R10-SPLIT --part 3` renders `dispatch/fixer-r10-split-p3` (self-test arm "the CLI forwards --part to the group path"), and a flag-path repair with `--topic r10-split-p2` keeps the part line (arm "a flag-path repair of part 2 on its own ref keeps the part's line"); `--topic` with `--group` is refused because the part topic is derived, which is not a contradiction. PC-1113-09 built (`--design-requested`). PC-1113-08 (D (vi), a carry weighed at one fifth when the roster marks it `kind: text`): not built, raised as a departure below: no roster carry can hold such a mark.
- carry 17 (the dispatch scripts' three traps): dismissed, each trap is already a self-test arm of the file that fires a dispatch (`git grep -n reviewed-head -- tools/audit/seat` names `cloud_dispatch.py` and `bus.sh`): relay-minted nonce reused, no second bus dispatch: `cloud_dispatch.py` arm "a nonce the relay minted is re-recorded by the seat fired with it, with its model, minting none"; first round has no `--reviewed-head`: arm "a later round's reviewer renders its packet with --reviewed-head ... null: a first round's render names no reviewed head"; payload line 1 verified: arms "every role's prompt ends its first line with its seat key" and "a published <role>'s stub ends its first line with the seat key its whole prompt carries". The scripts themselves are out of tree (design section 1).

## Head

`093b85fdd46824d82dc96350ad8737b9425dac39` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4075.md`. The authored code head is `c7205bee734cfd54963bb66d264d7c93210fe3c4`.

`badf1536363349ad3e0f61288449f1989694e01f` merges origin/main `6c36d87a3b` into the authored code head `c7205bee734cfd54963bb66d264d7c93210fe3c4` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

c7205bee734cfd54963bb66d264d7c93210fe3c4 (origin/main e648b60aaeb6c4bd77fcbc8c9ecd2e235413c25e, 2026-12-03T23:58Z).

## Mutation proof

- `mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant 'tools/audit/seat/review_packet.py:678 LINE_REVERT' --cmd 'python3 -I tools/audit/seat/cloud_dispatch.py --self-test'`: `PROOF tools/audit/seat/review_packet.py:678 LINE_REVERT: killed by tools/audit/seat/cloud_dispatch.py, which the diff changed; green on the head and on an inert edit`
- Hand mutations (added lines, `HAND-OWED`), each run as `python3 -I tools/audit/seat/cloud_dispatch.py --self-test` on the mutated file and restored:
  - block read removed (`pline = part_line(...)` only): `211 checks, 3 failed`
  - unplaced check disabled (`if unplaced:` to `if False:`): `211 checks, 2 failed`
  - departure gate removed (`design_requested(...)` to `pass`): `211 checks, 1 failed`
  - `DEPARTURE` unanchored (`^[ \t]*` dropped): `211 checks, 1 failed`
  - head: `211 checks, 0 failed`
- `prepr.sh` diff mutants (MUTANT_CMD the self-test) drew three survivors at fad49b9e69, each now killed at the head, checked by hand:
  - `cloud_dispatch.py` `design_parts` blank-line skip (`if not line:` to `if False:`, GUARD_OFF): the fixture block now holds a blank line; the self-test exits on `Refusal: the design's parts block holds ```.
  - `dispatch_group` design tip fetch (`_git(repo_dir, "fetch", "-q", "origin", approved)` deleted, CALL_DEL): the fixture note is committed in a separate clone, so the dispatching clone must fetch it; `211 checks, 3 failed`.
  - `design_requested`'s `return tip` (RETURN_DEL): the return was unused; the function now returns nothing, so the site is gone.

## Null control

- No parts block (an approved tip holding no design.md): `--part 2` of R10-DSPLIT still renders `Part 2 of 2: build carries 5-7;` (self-test arm "null control: an approved tip holding no design.md keeps the index cut"); an undesigned group's split arms (R10-SPLIT, R10-CLASH, R10-FIVE) are unchanged and pass.
- An index in `owner:` or `dismissed:` alone counts as placed (arm "every pending index outside the block refuses, named; an index in owner or dismissed alone is placed").
- `--design-requested`: without it a designer for R10-X refuses; a BLOCKED.md naming "Design departure:" mid-line refuses; a fixer, or an L group, with the flag refuses.
- The old-format part line is still read: `review_packet.py --self-test` `140 checks, 0 failed`, its P593 arms unchanged.

## Figures

- `python3 -I tools/audit/seat/cloud_dispatch.py --self-test`: `cloud_dispatch self-test: 211 checks, 0 failed` at the head.
- `python3 -I tools/audit/seat/review_packet.py --self-test`: `review_packet self-test: 140 checks, 0 failed`.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir $D`: `MODE: SCOPED -- 2 script(s) run, 36 scoped out` (tests/doc_claims.py, tests/entities.py).
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 449 checks PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: exit 0, every check `ok`, no FAIL line.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- Roster carry shape (why D (vi) is unbuildable as written): `python3 -c` over `dev/programme/rosters/*.json` counting carries that are not strings: 0 of 3275 (2466 in wave-r10, 791 in wave-r11, 18 in wave-r9); the rule: `not isinstance(c, str)` per entry of each group's `carry`. Null: a dict carry would count 1.
- Seams of the cut (design section 5 enumerator): `git grep -n -E "part_line|part_split|PART_CARRIES" -- tools/audit/seat` returns only `cloud_dispatch.py`, all changed or unchanged by intent here; the line's readers, `git grep -n -E "build carries" -- tools`: `cloud_dispatch.py` `PART_LINE` (widened) and `review_packet.py` `part_carries` (widened); both read the labelled line in the self-test arm "the block's part line is read back as its build set by review_packet and inherited by a repair".
- Predicate domain, `PARTS_ROW`/`PARTS_SET`/`DEPARTURE`: the self-test drives an unknown line (`p2: 1`), rows out of order, a block with no row, a non-`parts` fence, an empty note, the design note's own eight-line block, a second block after the first (first read), indented and mid-line departure lines: 9 inputs.

## Red checks

none

## Forward-carry

- D (vi), PC-1113-08: the design weighs a carry "a roster `kind: text` marks", but every roster carry is a plain string (0 of 3275 non-string, figure above) and `roster_lib.carry_mark` treats any trailing mark as not pending, so no carry can carry a kind without a roster schema change, which is outside this part's seam (D-cut owns `cloud_dispatch.py` alone). For a designed group the parts block already places any number of light carries in one row; for an undesigned M group the orchestrator rules whether the weight lands as a roster field (roster_lib, brief_lint) or is dropped. Pending orchestrator ruling. Carry: R11-CARRY-TOOLCHAIN
- Part 2 onward is cut by the design's block once this merges (`p2 D-stop: 2 9 11 12 13`); carry 4 (part E) and carry 2's residue (D viii) per the ruling at c33c356248; part A waits on the owner's carry-3 ruling. Carry: R11-CARRY-TOOLCHAIN

## Friction

- fixer.md: contradiction: the design's D (vi) names a roster `kind: text` carry mark the roster format cannot hold (figure above); raised, not built. Carry: R11-CARRY-TOOLCHAIN

