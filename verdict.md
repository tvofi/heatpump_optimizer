Fix review: merge 324ee832aae81a54ce0133ea46cbb16ec9301b94

pending-ci: gate

The combination only. This head is ab86d4493bc5 (learners-admission-F, which holds #4908 and #4914 at 3fc2b8a5ddc7) with five heads merged on it: #4909 at 30cde02f13c3, harn-d15 at a9e1556fd8cd, entry-config-F at 12d93629de2d, #4911 at e5f718e3c0f4 and #4913 at 7b9f96e939c2. Each part has a merge verdict of its own at that commit, and those stand for the changes themselves; none is repeated here.

## The merges

Each of the five steps is byte for byte git's automatic merge of its two parents, recomputed here. No commit of the batch adds a line of its own. The head merges with main b3809bfe1a, and with 5d92b1e54c, without a conflict. No version, manifest, release-note, claim or golden file is in the diff. Every budget row in it goes down.

## What git cannot see

`ev/combination_scan.py` reads the head and its parts, each against its merge base with main. #4911 reached main while it ran, so its own changes fell out of the scan, and I read them by hand against its earlier base 744e9a7735ba: it removes one function, `driving_grade.book_keys`, which nothing calls, and its old store keys are named only by the check of a book kept under the previous release. #4913 changes one test file.

- Every use of a package name through an import, a module alias or a "file.py::name" string, in the package, the tests, the harnesses and the audit tools. None is left without its definition by the combination alone.
- 34 names removed or changed by one part (signature, default or constant). I read every call of those that take new arguments or return something else, among them `_fold_flow_lift`, `_freq_fold_blocked`, `_step_duty`, `_price_series` and `_apply_unsolved_payload`: all use the new form. The removed store fields have no user left but two comments.
- No name is defined by two parts of the scan, and no module, class or literal table defines one twice.

The one place where two parts meet in meaning is the factory reset. entry-config-F takes the undo point after the entry is unloaded, and learners-admission-F puts the duty switch's and the room source's learning into that same point. Read through: both records hang on the coordinator, not on the loaded entry; an unload stops the listeners and leaves what was learned, so the undo point still holds it. The two lists of stores that a reset walks side by side have the same seven names in the same order.

Store fields added by three parts (issued forecasts, the energy by price, the sensors a learner was fitted on) come under entry-config-F's stricter load. Each declares its kind, and what its writer stores passes it.

One owner per write: no part adds a second writer of a pump output. The notices of a plan under a floor are written by `issues.note_plan_breaches` alone, with the entry in their id.

## Run on this head, by me

`tests/closure.py no-copies`, `tests/structure.py`, `tests/typing_ruler.py` with the pinned checker, `tests/class_ratchet.py` (27 classes, 0 failed), `tests/finite_boundary.py` (160 of 160) and the freeze of `tests/features.py`: all pass.

## Notes

- Note: two comments name what entry-config-F renamed: `_unflag_numbers` in `tests/features.py`, and `_reading`/`_readers` in `tools/audit/classes/n_restore_race.py`. Carry: dismissed: both stand on that part alone too, and mislead nobody about behaviour
- Note: not run by me: every other suite, the mutation sites and the gate. Carry: dismissed: owed by the cloud test at this head, see `pending-ci`
