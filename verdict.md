Fix review: merge cdd6d942302d389b0759e5b5b1d80f1ebfe02f78
pending-ci: gate

Group R12-SEAM-structure-counters-F (D7-s1-01, D7-s1-02, D7-s1-05, D7-s1-06, D10-s3-02 and the carried dead-code rule). Review round 1. Base 663c82dd84f4ed1196b5969c27a4129339192082; findings read again at 37ae88a3abb304c3f3e25c144e370250000911cf. The head was read again before publishing and had not moved. No finding blocks.

The finder's harness is on no ref I could find either. Every reading below is from my own probes, written from the finding texts, so it is the reviewer's instrument and not the finder's.

## Findings at both ends (my probes)

| Finding | 37ae88a3ab | cdd6d94230 |
|---|---|---|
| D7-s1-01, cycle forms | missed: rebound flag (plain, annotated, augmented, loop-bound), `__import__`, built `import_module` name; false cycle under an aliased flag | all read right; the relative, absolute and typing-flag controls are unchanged |
| D7-s1-02, coordinator parameters the scorer sees and the ratchet misses | 22 of 455 | 2 of 456, the two the body names; none the ratchet sees alone |
| D7-s1-05, private reads | `vars`, `__dict__`, `.get`, `attrgetter`, both `__getattribute__` forms missed | all counted once; five nulls read 0 |
| D7-s1-05, packed parameters | unpacked, indexed, aliased and loop-keyed packs read 0 | 13 of 13 each; plain control 13 at both ends |
| D7-s1-06, copies for a true 2 | 6 by keyword, 4 inside a comparison or attribute | 2 in all six forms |
| D10-s3-02, entry parameters without a type | 57 at 663c82dd by the new rule, 0 by the old one | 0 |

## Production: no setup can read worse

I stripped annotations, docstrings and `TYPE_CHECKING` blocks from all 133 modules at 663c82dd and at the head and compared the code. The only differences are `prices` becoming `price_rows` (a count), its one reader in `debugger.cycle_row`, and an import of `Sequence`. Every changed module has postponed annotations. No plan and no write can change, so every row of the D12 matrix is the same before and after and no plant run is owed. No reader of the removed property is left.

## Numbers

- `tests/structure.py` at the head: exit 0, all 26 metric rows equal to the budget file. `tools/policy/budget_raise_gate.py --base 663c82dd --head cdd6d942`: 0 raises; a new metric is not a raise by its rule.
- Earned or instrument: the head's `tests/structure.py` on the base package reads `class_excess_loc` 16075, `coordinator_module_reach` 12, `max_class_loc` 7212, `module_excess_loc` 21160, `name_kept_members` 35, `inherited_excess_loc` 810. So the sharper engine costs 35 lines, the code pays 38, and every fall in the budget file but `inherited_excess_loc` comes from the code. That one was already 810 at 663c82dd, as the body says. The payment is mostly docstring history, which `fixer.md` allows as spent prose; I read both docstrings and the rules they state are kept.
- `coordinator_module_reach` = 12 is reach the old engine could not see and is the same on the base package. It is no hidden growth. The body puts the choice of row before tvofi, which is right.
- `vector.py`: 25 metrics, `coord_footprint` 2499 to 2500, all others equal.

## Mutants (mine, each on a private copy, unmutated run green)

19 reverts of single rules in `tests/structure.py`, the three metric files, the census and `price_rows`: 17 are caught (16 by a named check; the old census condition by reading 0 instead of 57 on the base). The two alive are notes 1 and 2.

## Suites

At the head, exit 0: `tests/debug_collect.py`, `tests/finite_boundary.py`, `tests/doc_claims.py`, `tests/arch_score.py --stored` (94 checks), `tests/typing_ruler.py --mypy` with the locked tools (also green at the base), `tools/policy/budget_raise_gate.py --self-test`, and `tests/env_drift.py --all` against the base: 57 scenarios, no unclaimed drift and no stale fixture.
`tests/entities.py`: not finished here after 3339 green checks and 0 red of its own; left to the gate. `tests/features.py`: not finished here after 6428 green checks and 0 red of its own; left to the gate; its changed check, "four published properties and views", is green.
Not run here: `tests/arch_score.py` in full, `tests/stress.py` and the rest of the scoped gate, which CI runs.
Claim files, goldens, `VERSION`, the manifest version and the notes heading are untouched. The head merges into main without a conflict. The red history was not read in this box, and the head had no check runs when read.

## Notes, none blocking

1. Note: unpinned-branch: removing the `Awaitable`/`Coroutine` arm of `annotation_shape` in `tests/structure.py` leaves every counting rule green. The body's 63 edits do not cover it. One annotated case pins it.
Carry: R12-ARCHSCORE-COUNTERS
2. Note: unpinned-value: `debugger.cycle_row` writing 0 instead of `coordinator.price_rows` passes `tests/debug_collect.py` and `tests/finite_boundary.py`. The property is pinned, its reader is not. The stand-ins were as blind before this diff, and the field is diagnostic only.
Carry: dismissed: diagnostic field, gap older than this diff
3. Note: census-spelling: the entry census passes `"Any"` in quotes, `Any | None` and `Optional[Any]` on each of the 155 entry parameters. None is written that way today.
Carry: R12-ARCHSCORE-COUNTERS
4. Note: entry-by-another-name: `scenario_offer.py` takes the config entry as `owner: Any` in three functions, as do `price_model.pull_prices` and `arbiter_record.persist_record`. The body claims only parameters named as an entry. In `scenario_offer.py` the value is only handed on as an owner key.
Carry: dismissed: opaque owner key, outside the stated set
5. Note: scorer-residue: `private_cross_module` still misses `getattr(m, n)` with `n` looping over literals (the ratchet's own rule reads it) and `inspect.getattr_static`; a slice or a negative index of `*args` is not counted; `__import__("b", ..., 1)`, `"%s.b" % __package__` and `.format` give no import edge. `ABOUT.md` and the docstrings state the computed-name residue, not the loop.
Carry: R12-ARCHSCORE-COUNTERS
6. Note: stale-figure: the body says the scorer merges into 9607b6d720 without a text conflict. The three metric files do; `tools/audit/archscore/ABOUT.md` conflicts. Whoever merges second resolves that file.
Carry: R12-ARCHSCORE-COUNTERS
7. Note: carry-missing: D7-s1-03 and D7-s1-04 are handed to #4862, but the round-12 roster lists both only under this group. R12-ARCHSCORE-COUNTERS holds neither as a finding nor as a carry, so they are lost when this group closes. The roster needs both moved there.
Carry: R12-ARCHSCORE-COUNTERS

RESULT blocking_findings=0 count
RESULT notes=7 count
