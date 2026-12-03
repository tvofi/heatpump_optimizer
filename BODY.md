The nightly drain (`drain_pool`) ordered the unpinned stock by a seeded hash with no memory, so it re-drew anchors that had already survived on the same line text. This change records each night's survivors in `tests/mutation_survivors.json` (anchor → `old`, run, head). `mutation-ledger-push` writes the file through the same `ci: record nightly kills` push that pins kills (`record_survivors`). `drain_pool` now orders every anchor recorded on its current line text after every unmeasured anchor, so an edited line counts as unmeasured again.

The record is no disposition. `unpinned_sites` never reads it, so a site stays unpinned and counted until a killing check or a `survivor_triage` verdict lands. `record_survivors` keeps a row only while its (anchor, `old`) is still unpinned in the inventory the push writes onto, so a pin, a triage or an edit retires the row.

Design choices:
- **Survivors are drawn last, not excluded.** The owner order says the drain "re-draws a survivor only once its line text changed". This change instead draws a recorded survivor only when no unmeasured anchor fits under the cap. While the unmeasured stock fills the slice, that is the same thing. Once the stock runs out, excluding survivors would make the drain `skip-nothing-drivable` and leave no path for a killing test that landed later.
- **One tracked file, not one row per site.** The brief names one file beside `tests/mutation_ledger/`. Rows under the ledger directory would sit beside the dispositions and fail `layout_problems`.
- **The file ships as `{}`.** The writer's grant grows only by modifying it in place. A writer that adds, deletes or touches a sibling name is refused, both on the working tree (`drain_write_set_problems`) and on the commit it sends (`drain_push_problems`).
- **Decision 0011's write set is amended** to name the file. That is policy, so it needs the owner's approving review.
- **A row keeps the run that first measured it,** so a re-applied push (the job's 3-try loop) rewrites nothing.

Classification: `tests/mutation_survivors.json` is on `tests/closure.py`'s `INERT` list. No gate script reads it; the functions that read and write it are pinned in `tests/entities.py` on temporary files.

## Head

`e69a97d03d12636c9d3d8b633a6d41507bccf462` (`handoff/r11-remerge-4039`): a merge of origin/main 9efc23202f2172208c822244580df78b2944b06b into the PR head `97fa90c9f2cb45a6bf46fdacd80a3f8db5ea4311`, with no change to the PR's own diff. Figures, mutants and the `tests/entities.py` run were taken at `ed6e545982` (its own diff is unchanged since).

## Mutation proof

Failing checks first: at the base tree with the new checks added, `PYTHONPATH=tests/hastub python3 tests/entities.py` failed all four new checks (`drain_pool() got an unexpected keyword argument 'survived'`, `no attribute 'drain_survived'`, the record refused by the write set, the wiring check).

Hand mutants (none of the added `.py` lines is outside `tests/` or `dev/`, so `prepr.sh`'s mutant draw has nothing to draw). Each mutant was applied to the head and the four new checks run alone, by a scratch driver that `exec`s the exact block from `tests/entities.py`. All 15 were KILLED:

| mutant | failing check |
|---|---|
| `drain_pool` sort key ignores the record | --drain draws every unmeasured anchor before a recorded survivor on unchanged line text |
| `measured()` ignores the `old` text | same |
| `write_drain` writes no `survived.json` | a night's survivors are recorded by anchor and line text, and leave once pinned or edited |
| shard merge keeps one shard's `survived.json` | same |
| `drain_survived` counts kills and timeouts | same |
| record keeps pinned or edited rows | same |
| record adds a survivor whose line changed | same |
| re-apply rewrites the run | same |
| unchanged record reads as changed | same |
| write set refuses the record | the ledger writer may also rewrite the survivor record in place, and nothing beside it |
| write set admits add, delete or sibling | same |
| push set refuses the record | same |
| push set admits deleting the record | same |
| `main` drops the record from the whole-night slice | the nightly drain reads the survivor record and the ledger push writes it |
| push step stages no record | same |

Two first-round survivors were closed by tightening the checks. The changed-text null-control record now names exactly the seed's own slice, so a record read without its text moves that slice. The wiring check now counts both `survived=survived` calls.

## Null control

- With no record, `{}`, a record naming no stock anchor, or a record naming the seed's own slice on other line text, `drain_pool` returns the same slice, site for site, as with no `survived=` argument, over 8 seeds (check 1).
- On the real tree, the head's `drain_pool` with no record draws the same 320-site whole-night slice as the base's for seed 46784374957: sha1 of its anchors `2d454179b2b3` at both (`survivor_repeats.py --tree`, below).
- Each night's repeat count carries a self-pair control: the night against its own survivors must read at least its survivor count, or the cross-head mapping is blind. All 19 nights pass it, with 0 unmapped rows.

## Figures

Run at merge base `7c9ffb609dca` and head `7404b9d346`, 2026-12-02T22:55Z. The logs are the `mutation-ledger (K)` job logs of the 20 scheduled Nightly runs on `main` from 2026-11-13 to 2026-12-02, fetched with `gh api repos/tvofi/heatpump_optimizer/actions/jobs/<id>/logs`. 19 of the 20 have a `DRAIN SHARD` header: 46089932383 has none and is left out. Instrument failure: the shard artifacts (`survivors.txt`) could not be downloaded, because the agent proxy refuses the artifact blob host. The rows were read from the job logs instead.

- Before, cumulative: 240 of the 1264 sites evaluated on nights 2–19 were an earlier night's survivors on the same line text (19.0%). Command: `python3 dev/audit/harnesses/survivor_repeats.py SHA=LOG,... (19 nights, oldest first)`. Rule: evaluated is a `pinned`/`UNPINNED` row not `skip-budget`; a survivor is `UNPINNED … -- lives`; rows are mapped to (anchor, `old`) by `inventory()` at each night's own head.
- Before, the last two nights (19a1d2835f, then 590abfb4ab): 11 of 29 and 18 of 62 evaluated sites were repeats of any earlier night's survivors. Only 0 of 62 repeat the single prior night's survivors, so the repeats come from the accumulated stock, which is what a persistent record removes. Same command.
- After, at the head: with seed 46784374957 and cap 320 (4 × `--max 80`), the 1115 unpinned sites hold 379 recorded-survivor anchors still on the same text. Drawn with no record, 152 of the 320 sites are recorded survivors; drawn with the record, 0 of 320. Command: same, plus `--seed 46784374957 --tree <head> --tree <base>`. Evaluated sites are a subset of the drawn slice, so 0 drawn repeats means 0 evaluated repeats on that night's inputs. The after-figure from two real nightly runs exists only once this merges and two nights record; the harness above re-measures it from their logs.
- `tests/entities.py`: 2855 checks at the head (2851 at the base, plus 4 new). Command: `PYTHONPATH=tests/hastub python3 tests/entities.py`.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED. `python3 tools/audit/archscore/score.py --diff 7c9ffb609dca`: `Architecture score: dS +0.0000 NULL` (no production module touched).
- Gate scope: `tests/closure.py select` prints `MODE: FULL` because `.github/workflows/nightly.yml` changes the gate itself. Run locally: `tests/entities.py`, `tests/closure.py selftest`, `tests/harness_headers.py` (112 passed), `tests/layout.py`, `tools/audit/seat/tmp_paths.py --check` (0 refused).

## Red checks

`tests / fast (3.14, 3/4)` was red at `e5338054d1` (job 143900431180): `python3 tests/doc_claims.py` FAILED on its comment-ratchet check, `no tests/ or production comment or docstring gains a sentence over 40 words`, refusing `tests/entities.py` long units 405 -> 409 and `tests/mutation_table.py` 61 -> 62 (scope total 2280 -> 2285 against base 7c9ffb609d). The branch's own comment sentences caused it; `97fa90c9f2` (`entities, mutation_table: split the five survivor-ledger comment sentences`) repaired it and the check is not red at that head or after. The cheaper detector exists: `python3 tests/doc_claims.py` (24 s in that job) run before the handoff; `tools/pr/prepr.sh` does not run it (it names it only in a comment at line 3014), so the process state is that no local step covers the comment ratchet. Standing cost of closing that: one 24 s run per handoff. No countermeasure is built by this pull request; the detector is named here for the root-cause seat's count.
- `tests / nightly-status`: job 144018915138 at 97fa90c9f2 prints `NIGHTLY FAILED: nightly-ha (stable), slow failed in the last verification dispatch` and exits 1; the red it reports is main's own dispatched run 46965669175 (head b622014; failing jobs `nightly-ha (stable)` 143765814637 and `slow` 143765815502), which this diff does not touch. Not owed: `nightly-status` grades main and is outside the set `python3 tools/audit/seat/merge_train.py owed-reds` prints, and the red is one the branch inherits from main's run.

## Forward-carry

none

## Friction

none
