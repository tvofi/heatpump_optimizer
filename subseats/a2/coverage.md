# Coverage -- finder sub-seat a2, D7 step M7 (zero-floor cells, dead/unused family)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, worktree wt-a2. All harnesses in `harnesses/`, run
from WT root as `PYTHONPATH=tests/hastub python3 harnesses/<name>.py` (copy `harnesses/` to WT first;
`_a2lib.py` must sit beside each script). Raw logs: `h2.log` ... `h7.log`, `holds.log`, `census*.log`, `h5full.log`.

## Examined

| metric (archscore) | implementation read | holes tested | result |
|---|---|---|---|
| dead_members | tests/structure.py `measure` top_level_defs (3080-3097), `bound_references` (559-607), `is_dead_symbol`, `dynamic_reference_audit`, `dead_members` (2852-2990), `Package` (1964-2075); vector.py `structure_rows` | dead code referenced by dead code (mutual pair, dead chain), dead closure, tuple-bound constant, keep-alive respellings | 4 holes (F1, F2, F6, F7) |
| public_unused | metrics/public_surface.py (whole), metrics/common.py `Pkg.tops` | mutual public pair, tuple-bound public constant | holes in F1, F6 |
| unread_private_globals (C7) | counters.py `unread_private_globals` | self-loading registry, class-body registry, tuple-bound private | holes F2, F6 |
| _inlined_bases (C4) | counters.py `flatten` | mixin base in another module | hole F5 |
| coordinator_private_reach | structure `CoordinatorRoles` (2639-2775), `private_reach_sites` (2786-2828), vector.py C5 wrapper | helper-returned coordinator, tuple-unpacked local, `vars()` subscript | hole F4 |
| import_cycle_modules | structure `import_cycle_modules` (927-983), `type_checking_ids` | absolute self-import (from / plain), constant-name import_module | hole F3 |

Each hole was checked against ABOUT.md (counter table, every "what it does not see" list, known limits) and
planted/cases.py `KNOWN_OPEN` ({04zz1, 55}); none is listed there. ABOUT.md's nearest text is noted in the
finding where one exists (F6: the `Pkg.tops` unpacking disposition, written for the C17 resolver).

Independent census (`harnesses/a2_reach_census.py`): AST reachability over all 128 modules, 6012 symbols,
roots = module-level code, decorators/bases, HA convention names, HA stub base members, dunders; tests are
not roots. Conservative and `--strict` modes both read 0 unreachable; the control (`a2_census_control.py`)
sees all 7 planted dead symbols in both modes; with the dynamic f-string rule dropped (`--strict --no-prefix`)
exactly the four `DYNAMIC_REFERENCES` constants surface, and the runtime sentinel (`a2_dynamic_sentinel.py`)
shows all 4 fetched by `_tabled_values({})`. No truly dead symbol exists at baseline that the counters read as 0.

## Not reached, and why

- Holes in the counters' FALSE-POSITIVE direction (live code read dead, e.g. `operator.attrgetter("n")`,
  a class-body name table) -- out of the assignment (holes = misses of the defect).
- The name-based arm (an untyped `x.N` keeps every `N` alive) in `bound_references` rule 4, public_surface's
  method census and `dead_members` (name_kept_members) -- documented in the metric docstrings and budgeted as
  name_kept_members (37); not re-filed.
- Nested defs are also not censused by my own census (so it cannot see F7's defect class at baseline);
  a dead closure scan of the baseline was not run.
- M1 cells and the non-zero archscore metrics -- other sub-seats' assignment.
- The census's class-family resolution covers `Name` and `module.Name` bases only, and the HA stub lacks
  `ConfigFlow`/`OptionsFlow` (their members kept wholesale in conservative mode, `async_step_*` only in strict).
