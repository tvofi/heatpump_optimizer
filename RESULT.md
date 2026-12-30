patch ready

Patch for 820242c65bb0f6e8631a0d9b985768e3d2442776 (`git apply patch.diff`). Findings 2, 3 and 5 of `probe/pre-t-review-brc2-rest-820242c6` are repaired, with the text part of finding 9. The physics, `features*.py`, `guard_pins.py` and the claims are untouched.

**For the orchestrator.** Three files outside the named list are changed: `comfort_band.py`, `presets.py` and `assistant_flow.py`. None is on the list of files that are not mine. `assistant_flow.py` changes by 4 lines, because the assistant repeats these refusals and would otherwise show a gap where the temperature belongs. The rule itself stands in `comfort_band.py`, the module for rules between fields, and `PRESET_WARNING` moved unchanged to `presets.py`. With all of it in `config_flow.py` four structure budgets broke; now none does that the head did not already.

## Finding 2: a combi answer that cannot work

- **Repair.** `comfort_band.combi_store_fault`: an answer in `COMBI_STORE_VALUES` with `one_store` false is refused as `combi_needs_store`, on the Combi store field. All four rows of the review's table are refused, for a layered and for an unanswered store. The hot water tank page asks the same rule: the two parts together under 100 L.
- **A house that already stands so** can save its other settings. This follows finding 3's rule; the base refused every save there. Choosing another answer that cannot work either is still refused.
- **Text**: rewritten in all six languages. It names the 100 L of both parts together, and "Two separate tanks" as the way out.
- **Test**: `combi_store_rule` in `tests/config_flow_steps.py`. Mutants: below, "2:".

## Finding 3: the maximum check

- **Repair.** The same function compares the shortfall before and after the save, and refuses only when it grows. The house of the review (effectiveness 0.6, maximum 55) saves its tank room temperature again. Lowering 70 to 55 is refused; raising 55 to 60 is saved.
- **A type chosen in the same save** is judged with the numbers it writes. Before, 0.75 of a fresh-water station was stored after the check had read 0.85.
- **Text**: "the combi store has to reach 69 °C, but Maximum buffer tank temperature stops it at 55 °C". The figures are placeholders, filled on every page that can show the text, the pre-fill and the assistant included.
- **From the other pages.** The shared save path asks the rule once for every page: Hot water (minimum or limit raised), Hot water tank (colder inlet), and the pre-fill. Each shows it on a field of its own.
- **The outlet limit is a note, not a refusal.** The design's section 6 refuses a store *maximum*; section 3 lets the pump's limit hold the store and accepts it. The note stands on the building, hot water, hot water tank and thermal model pages: held at, degrees at the tap, needed in the tank. It is also shown to an upgraded house whose maximum is too low.
- **Test**: `combi_store_rule`; `tests/generality_matrix.py` holds the refusals over its rows. Mutants: "3:".

## Finding 5 and later texts

- `README.md`: `dhw_split` is gone from three rows. They now say that the whole electricity of a hot-water charge counts, the heat left in the heating part included (measured: 2 kW at share 0.7 is booked as 2 kW). The Repairs notice has its entry.
- `docs/architecture.md`: `dhw_split` is gone.
- `docs/configuration.md`: the limit of the hot-water part and of the heating part, the maximum, the room sensor (it serves both parts), and the Combi store row.
- **Two false sentences the review did not name.** "Not on a combi store" in the paragraph on priced compressor switches: the head dropped that exclusion. And the card's hot-water chip "absent on a combi store": the head gives hot-water prices there.
- A stale second row for the temperature after the mixing valve is deleted. It had an old label and repeated the next row.
- Field help and the notice, six languages: the internal shares are gone, "together they are the whole tank" names the other field, and the limit's help says what holds for each part. No native reader has seen the five translations.
- **Test**: `check_combi_dhw_split` in `tests/doc_claims.py` compares the figures in the docs with the model's. Mutants: "5:".

`tests/generality_matrix.py` was red on every row at this head (101 of 101, `DhwStore` has no `combi`). It is repaired: a combi house is built by `combi_store`, and 0 rows fail. Four rows with a 55 °C limit on a store kept under 52 °C now stand for an upgraded house. They check that its page saves, that choosing such a store anew is refused, and then the plan as before.

## Findings for others, not repaired

1. `optimizer.py`, `_avoid_priced_switches`: the base left combi stores out ("a feasibility repair and never a scored candidate"). The head runs the pass on them. No reason is stated. Carry: R12-OWNER-COMBI-LAYERED
2. Quick setup can turn hot water off in a combi house without this rule; the base did not ask there either. The store then stays inactive. Carry: R12-OWNER-COMBI-LAYERED
3. The assistant saves page by page, hot water before building. A proposal that raises the limit and the store maximum together is refused at the first page. By reading, not run. Carry: R12-OWNER-COMBI-LAYERED
4. The note is seen when a page is opened. Someone who saves an outlet limit and closes does not see it until the next visit. Carry: R12-OWNER-COMBI-LAYERED
5. `valve_store.py`: three comments over 40 words keep `doc_claims.py` red. Carry: R12-ONE-ENGINE
6. The card's script still says in a comment that a combi store has no hot-water price, and the diagram still calls one 530 L store "Buffer tank (265 L)". Carry: R12-OWNER-COMBI-LAYERED
7. Findings 6, 7 and 8 of the review lie in files that are not mine. Carry: R12-OWNER-COMBI-LAYERED

## The review's own harness

`harness/combi_refusals.py` on the patched tree: `logs/combi_refusals_patch.txt`. The four broken stores are refused; the locked page saves.

## Mutants

Each repair taken out in a copy; the named test must fail. The two null rows are the unchanged patch.

```
null (nothing changed), docs
    tests/doc_claims.py rc=1, 1 FAIL
      FAIL no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet)
5: the attribute that is gone is back in the docs
    tests/doc_claims.py rc=1, 2 FAIL
      FAIL entity and docs no longer expose the deleted one-node dhw_split attribute
      FAIL no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet)
5: a wrong held temperature in the docs
    tests/doc_claims.py rc=1, 2 FAIL
      FAIL the docs' combi store figures are the model's (45 °C at the tap, and the heating part's own limit)
      FAIL no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet)
5: the notice has no entry in README
    tests/doc_claims.py rc=1, 2 FAIL
      FAIL every surface has its home, or a reasoned exemption that still names one
      FAIL no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet)
null (nothing changed), options
    tests/config_flow_steps.py rc=0, 0 FAIL
2: no refusal of a store that cannot work
    tests/config_flow_steps.py rc=1, 7 FAIL
      FAIL a combi store that cannot work is refused, with the reason: no throttling valve
      FAIL a combi store that cannot work is refused, with the reason: under 100 L in both parts
      FAIL a combi store that cannot work is refused, with the reason: hot water off
      FAIL a combi store that cannot work is refused, with the reason: the valve removed from a layered store
      FAIL a combi store that cannot work is refused, with the reason: the valve removed from an unanswered store
      FAIL a combi store that cannot work is refused, with the reason: another answer that cannot work either
2: a store made broken later is not seen
    tests/config_flow_steps.py rc=1, 3 FAIL
      FAIL a combi store that cannot work is refused, with the reason: the valve removed from a layered store
      FAIL a combi store that cannot work is refused, with the reason: the valve removed from an unanswered store
      FAIL the combi store rule holds on this page too: both parts under 100 L
2: a store that stood broken locks the page
    tests/config_flow_steps.py rc=1, 3 FAIL
      FAIL after its building error the same flow finishes
      FAIL after its building error the same flow finishes
      FAIL a store that already stands so does not lock the page
3: refused also when not made worse
    tests/config_flow_steps.py rc=1, 13 FAIL
      FAIL after its building error the same flow finishes
      FAIL an upgraded store too cool for the tap still saves the rest of the page
      FAIL after its building error the same flow finishes
      FAIL raising its maximum part of the way is saved
      FAIL after its building error the same flow finishes
      FAIL after its hot_water error the same flow finishes
3: the tap minimum is not in the comparison
    tests/config_flow_steps.py rc=1, 0 FAIL
3: the type chosen in the save is not judged
    tests/config_flow_steps.py rc=1, 1 FAIL
      FAIL a store maximum is refused and the needed temperature named: too low for the type chosen in this save
3: the options pages do not ask
    tests/config_flow_steps.py rc=1, 15 FAIL
      FAIL a combi store whose buffer max is below the hot-water set-point is refused
      FAIL a combi store that cannot work is refused, with the reason: no throttling valve
      FAIL a combi store that cannot work is refused, with the reason: under 100 L in both parts
      FAIL a combi store that cannot work is refused, with the reason: hot water off
      FAIL a combi store that cannot work is refused, with the reason: the valve removed from a layered store
      FAIL a combi store that cannot work is refused, with the reason: the valve removed from an unanswered store
3: the refusal sits on a field the page does not show
    tests/config_flow_steps.py rc=1, 2 FAIL
      FAIL the combi store rule holds on this page too: colder inlet water
      FAIL the combi store rule holds on this page too: both parts under 100 L
3: the pre-fill does not ask
    tests/config_flow_steps.py rc=1, 1 FAIL
      FAIL a pre-filled limit above the combi store's maximum is refused, and the needed temperature named
3: the pages give no figures and no note
    tests/config_flow_steps.py rc=1, 8 FAIL
      FAIL a store maximum is refused and the needed temperature named: lowered under what the tap takes
      FAIL a store maximum is refused and the needed temperature named: lowered further
      FAIL a store maximum is refused and the needed temperature named: too low for the type chosen in this save
      FAIL a store maximum is refused and the needed temperature named: too low when the store is chosen
      FAIL the combi store rule holds on this page too: the minimum raised
      FAIL the combi store rule holds on this page too: the limit raised
3: the note is always empty
    tests/config_flow_steps.py rc=1, 4 FAIL
      FAIL a store the outlet limit holds too cool for the tap is noted, others are not
      FAIL a store the outlet limit holds too cool for the tap is noted, others are not
      FAIL a store the outlet limit holds too cool for the tap is noted, others are not
      FAIL a store the outlet limit holds too cool for the tap is noted, others are not
3: the assistant gives no figures
    tests/config_flow_steps.py rc=1, 1 FAIL
      FAIL the assistant's review carries the figures of a refusal it repeats
3: one language names no temperature
    tests/config_flow_steps.py rc=1, 1 FAIL
      FAIL de.json: the reasons are there, name the needed temperature, and leak no share
5: an internal share is back in a text
    tests/config_flow_steps.py rc=1, 1 FAIL
      FAIL fi.json: the reasons are there, name the needed temperature, and leak no share
```

## Commands

Whole runs, `PYTHONPATH=tests/hastub`. `_BASE` in `logs/` is the unpatched head.

```
python3 tests/config_flow_steps.py | rc=0 | 70 s | ALL 1445 checks PASSED
python3 tests/generality_matrix.py | rc=0 | 20 s | RESULT generality_matrix rows=73 passed=73 failed=0 accepted=11 expected_refused=62 levels=240/240 pairs=28425/28425 missing_levels=0 missing_pairs=0 horizon_h=1 step_min=60 elapsed_s=19.03
python3 tests/validate.py | rc=0 | 39 s | NO ISSUES
python3 tests/layout.py | rc=0 | 14 s | layout self-test: ok
python3 tests/structure.py | rc=1 | 49 s | message: main's history keeps it and never a pull-request body.
python3 tests/guard_pins.py | rc=1 | 22 s | 2 of 937 GUARD PIN CHECKS FAILED
python3 tests/plan_view.py | rc=0 | 4 s | plan reason codes, price provenance and slot energy OK
node tests/setup_qa_render.mjs | rc=0 | 0 s | QA RENDERS WRITTEN
node tests/md_tables.mjs | rc=0 | 0 s | RESULT doc_misrendered_lines=0 count
python3 tests/doc_claims.py | rc=1 | 550 s | 1 of 493 checks FAILED
python3 tests/entities.py | rc=1 | 1801 s | 3 of 3495 ENTITY CHECKS FAILED
```

**The remaining reds are the head's own; the patch adds none.**

- `entities.py`: 3 of 3495, the same checks as on the unpatched head.
- `doc_claims.py`: 1 of 493, the comments in `valve_store.py`. The unpatched head had 4 of 491.
- `structure.py`: `recorded_at` names a commit that is not on main, as on the head. Every budget holds.
- `guard_pins.py`: 2 of 937, the same two as on the head. Run for comparison, not one of my files.

**Notes on the runs.**

- `tests/config_flow.py`, named in the job, is not in this tree. The option tests are in `tests/config_flow_steps.py`.
- `setup_qa_render.mjs` needs `tests/plan_view.py` run first; without it, it stops on a missing file.
- The mutant "the tap minimum is not in the comparison" shows 0 FAIL with rc 1: it stops the script at the older N3 assertion, before the first check.
- A first set of mutants was thrown away, because two runs shared a folder. The list above is one clean run on the final tree.

**Not run**: `features*.py`, `setup_outcomes.py` (it uses `generality_matrix.run_config_validators`, which changed), `stress`, `mutation`, `closure`, the typing ruler, and a live Home Assistant. That Home Assistant fills placeholders into an error text was taken from knowledge of its frontend, not seen here. The mutation ledger names lines of `config_flow.py` that have moved, so it has to be re-recorded with the rest.

