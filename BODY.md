`tests/case_closures.json` on main indexes past its own `files` list. eeea9ddee1 (`closures: prune the deleted helpers.typing stub`) deleted the stub's line (index 151 of 617) from `files` by hand and left `scripts` un-reindexed, so every index above 151 resolved to the next path and the top index (616) overran a 616-entry list. 7a5da466f6 then merged the combi-split side, recorded against the pre-prune 618-entry list, textually into that, leaving 617 paths against a top index of 617. `case_select.entry()` raises `IndexError`, so `merge_tables` (the ledgermerge arm for this file) fails on every merge that touches the table, and `plan` would read shifted span closures.

The table is rebuilt at path level with case_select's own reader, merge and writer, never an index edit: the pre-prune table (blob af171f82c8, at 4fc133a3e5, the merge base of 7a5da466f6) is resolved to paths by `_entries` with the stub dropped (eeea9ddee1's intent), merged by `merge_tables` with the combi-split side (7a5da466f6^1), the stub dropped again, and written by `dumps` in main's `files` order with main's `recorded_at`. Only index lists change; `blob`, `header_hash`, `at`, `hash`, `needs` and `seconds` are byte-equal to main's. A re-recording by `tests/derive_closures.sh --cases` was the alternative; it lost because it replaces every entry and its `at` with a new measurement, a much larger and non-reproducible delta for a defect that is purely in the encoding, while the path-level rebuild is reproducible byte for byte by the script below.

`case_select.index_refusals(table)` names each `header` or span index outside `files` (the condition under which `entry` raises); the self-test runs it over the committed table, with three planted fixtures as its null control.

Repair, run from the repository root at 004f30d3f5 (prints the committed table byte for byte; `cmp` reported no difference at this head):

```
python3 - <<'PY' > tests/case_closures.json
import json, subprocess, sys
sys.path.insert(0, "tests")
import case_select as cs
STUB = "tests/hastub/homeassistant/helpers/typing.py"
show = lambda rev: subprocess.check_output(["git", "show", f"{rev}:tests/case_closures.json"], text=True)
def drop(entries):
    return {k: dict(e, header=[f for f in e["header"] if f != STUB],
                    spans={s: dict(v, files=[f for f in v["files"] if f != STUB]) for s, v in e["spans"].items()})
            for k, e in entries.items()}
base = show("4fc133a3e5")
ours = show("7a5da466f6^1")
main_fixed = cs.dumps(drop(cs._entries(json.loads(base))), json.loads(base)["files"], json.loads(base)["recorded_at"])
merged = cs._entries(json.loads(cs.merge_tables(base, ours, main_fixed)))
head = json.loads(show("004f30d3f57ac9e9c82076b3eeba6d30821c2e62"))
sys.stdout.write(cs.dumps(drop(merged), head["files"], head["recorded_at"]))
PY
```

Out of scope, reported for routing: `tools/ci/selftest_closures.json`, which eeea9ddee1 also pruned by hand, does not have this defect's shape. It stores each step's closure as path strings, never as indices into a shared list, so deleting a line cannot shift another entry. A walk over its JSON finds 0 integer list members and 12278 path strings; the same walk's null control, over `tests/case_closures.json`, finds integer members (592 in header lists alone). The stub path is absent from it. Carry: dismissed: no defect of this shape, measured by the walk above

Root cause (defect-root-cause.md, second trigger: the table breaks the ledgermerge driver on any branch merging it, and a sub-second detector could have run at eeea9ddee1): the table has no prune command, so a deleted path is removed by hand, and nothing checked the index lists against `files`. Process state (a): no process existed for removing a path from an index-encoded table. The detector added here (`index_refusals` in the self-test) runs in under a second inside `case_select.py --self-test`, which `tests/entities.py` already runs, so its standing cost is that one check. It catches an overrun, not a shift that stays in range: a hand prune shifts every index above the removed line and is caught only when the top index overruns, which deleting a used path always does unless the last path is unused. The class-closing countermeasure (a prune that goes through `dumps`, or a check that `files` matches `dumps`' own re-derivation) is owed to a separate root-cause seat, not built here; dispatching it is a pending orchestrator ruling (the case-select groups P2 to P4 are done, so no live group owns the seam). Carry: R11-HOTFIX-CASE-CLOSURES

`tests/closure.py`'s `inert_read_owners` no longer widens from a recorded inert read of a file INERT names exactly. This PR's self-test reads the committed table, so the Linux recording filed `tests/case_closures.json` under `tests/entities.py`'s `inert_reads` (bot commit 4f75bd7e3723); its directory rule then made every `tests/` file select `tests/entities.py` (`affected(["tests/typing_budgets.json"])` read `['tests/entities.py', 'tests/typing_ruler.py']` against `['tests/typing_ruler.py']` at the merge base). A file can join INERT by a named entry only through a `tests/closure.py` edit, a gate file that runs the full suite, so a named entry's directory measures no unseen file; LICENSE's root-level exemption is the same rule's earlier case. Alternatives that lost: taking the table off INERT changes the pinned `is_inert("tests/case_closures.json")` expectation; re-deriving `tests/closures.json` without the read records a false table that the next full recording refuses (`INERT READS UNDER-APPROXIMATED`); dropping the live-table read from the self-test removes the detector this hotfix adds. On main's table the change selects identically: its only exact-INERT inert reads are `LICENSE` (entities.py, harness_headers.py), root-level and already unwidened (enumerated by `[(s, e) for s, v in inert_reads.items() for e in v if e in INERT]` over `git show origin/main:tests/closures.json`).

## Head

c0ccc87ad83c456e2e2dc0cf40945be750ccf9c7, descending from 4f75bd7e3723.

Measured against origin/main 004f30d3f57ac9e9c82076b3eeba6d30821c2e62 (merge base; origin/main tip 3f27f27d600a, no conflict by `git merge-tree --write-tree`), 2026-12-06T00:06Z.

## Mutation proof

`mutant_run.py --list --diff <base>...HEAD` draws no mutant (every added line is under `tests/`), so each mutant was applied by hand to `tests/case_select.py` and `PYTHONPATH=tests/hastub python3 tests/case_select.py --self-test` re-run:
- `index_refusals` predicate `0 <= i < n` -> `0 <= i <= n`: `FAIL the committed table indexes only inside its own files ... [([], [[], [], ['tests/x.py header: -1']])]`. Killed.
- predicate `not 0 <= i < n` -> `not i < n`: FAIL, the negative-header plant reads `[]`. Killed.
- predicate -> `if False`: FAIL, all three plants read `[]`. Killed.
- the `header` arm dropped from the walk: FAIL, the header-overrun plant reads `[]`. Killed.
- the fix's own revert, `tests/case_closures.json` restored to 004f30d3f5: FAIL with `tests/features_inputs.py header: 617` and three span overruns at 617. Killed.
- `tests/closure.py` `inert_read_owners`, the fix's own revert `if not dirs or e in INERT:` -> `if not dirs:` (HAND-OWED: `--list` draws nothing under `tests/`), applied in a detached worktree of c0ccc87ad8 and `PYTHONPATH=tests/hastub python3 tests/entities.py` run: `2 of 2897 ENTITY CHECKS FAILED`, exactly `FAIL a read of a file INERT names exactly selects only on that file, never its directory [owners={'tests/a.py': {'changed': ['tests/case_closures.json', 'tests/typing_budgets.json'], 'via': 'inert_reads (dir: tests)'}, ...}]` and `FAIL a diff inside one closure re-derives one entry, not eighteen [case=scoped rederive=['tests/entities.py', 'tests/typing_ruler.py']]`. Killed, for the reason the fix states (the `tests` directory widening).

## Null control

At 004f30d3f5, unmodified: `_entries(load())` raises `IndexError: list index out of range` in `case_select.entry`, and `merge_tables(t, t, t)` on the committed table raises the same. At this head `merge_tables(t, t, t)` returns `t` unchanged, so the written table is `dumps`' canonical form. The repair was checked against an independent reconstruction that does not use `merge_tables`: each index list in main's table is attributed to the side whose text it is byte-equal to (main-side lines resolved through the pre-prune `files`, combi-split lines through 7a5da466f6^1's `files`, the stub dropped), and the resolved path sets compared with this head's. All 330 index lists were attributed and 0 differ; the reconstruction's own control is that main's unrepaired table cannot even be resolved (`IndexError`).

## Figures

- `PYTHONPATH=tests/hastub python3 tests/case_select.py --self-test`: `CASE-SELECT SELF-TEST: PASSED (87 checks)` at this head; `1 FAILED (87 checks)` with main's table.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"`: `MODE: FULL` (`tests/case_select.py changes the gate itself`), left to CI.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` at c0ccc87ad8.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: at 4f75bd7e3723 `1 of 2896 ENTITY CHECKS FAILED`, the one being `a diff inside one closure re-derives one entry, not eighteen [case=scoped rederive=['tests/entities.py', 'tests/typing_ruler.py']]`; at c0ccc87ad8 `ALL 2897 ENTITY CHECKS PASSED` (the 2897th is the added pin).
- `python3 -c "import sys; sys.path.insert(0,'tests'); import closure as c; [print(f, c.affected([f])['case'], c.affected([f])['rederive']) for f in sys.argv[1:]]" tests/typing_budgets.json tests/case_closures.json LICENSE dev/audit/rounds/round20/new_probe.py SECURITY.md NOTICE` at c0ccc87ad8: typing_budgets.json scoped ['tests/typing_ruler.py']; case_closures.json scoped ['tests/entities.py'] (the exact arm, the read is real); null controls unchanged from the merge base: LICENSE and the absent round20 probe scoped ['tests/entities.py', 'tests/harness_headers.py'], SECURITY.md and NOTICE skip.
- `python3 tests/case_select.py plan tests/features.py --base $(git merge-base origin/main HEAD)`: `CASES: PLAN tests/features.py -- FULL (no seed ...)`, no exception.

## Red checks

- `tests / fast (3.14, 2/4)` (run 47575700387, at 4f75bd7e3723): `case_select.py run tests/entities.py --sample` fails `a diff inside one closure re-derives one entry, not eighteen`. Cause: this PR's self-test reads the committed table, closures-autofix filed that read under entities.py's `inert_reads`, and `inert_read_owners` widened a read of a file INERT names exactly to its whole `tests/` directory; repaired in closure.py at c0ccc87ad8 (above). Process state (c): the inert-read directory rule was followed and over-selected for a named INERT file, a case only LICENSE had reached, at the root, where it was already exempt. Cheaper detector: none cheaper than the fast lane that caught it: the read exists only in the Linux `strace` recording the closures job makes after the push, so no pre-handoff run could see it, and the rule change removes the class rather than detecting it.

- `tests / closures` (run 47568746835, at b43119246015): `INERT READS UNDER-APPROXIMATED ... tests/entities.py: tests/case_closures.json`, the INERT file this hotfix adds is read by entities.py and was not yet in its committed `inert_reads`. Repaired by closures-autofix in bot commit 4f75bd7e3723 (`ci: re-record closures`), as ci-autofix.md routes INERT READS. Cheaper detector: `python3 tools/pr/ci_predict.py --apply-inert` before handoff, which records the Linux (`strace`-only) inert dimension and so runs only in CI; this scoped hand-off left it to CI.

## Forward-carry

none

## Friction

- fixer.md-step5: cost: prepr ran scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`) as the hotfix brief orders; CI is the authority for the `MODE: FULL` scope. Carry: dismissed: the brief's own order, no process change asked

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


