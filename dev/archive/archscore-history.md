# The architecture score: history

Passages moved from `tools/audit/archscore/ABOUT.md`, unchanged and in their order there.

### What R9-EG-A4 moved

Widening the hub census to the scheduled cycle (C13) re-measured `hub_solve_writes` on all 87 stored
corpus vectors (`calibrate.py --measure-corpus --only-metric hub_solve_writes,footprint`; the footprint
re-measure, C12's, moved none). One corpus verdict moved: `c2a0448d` (GOOD, #1751) reads WORSENS, not
IMPROVES, because its forecast-seeded outdoor reading is one more live-state write in the cycle
(70 -> 71). The cycle-wide census charges a new reading the way it charges a solve value; a pull request
adding one explains the rise. `a1_N5_annotated_return` (NULL) is new and reads WORSENS: the wave's
#1867 disagreement, an annotated alias and a bare `return <name>` that the footprint counts as logic.

### What R10-ARCHSCORE-COVERAGE moved (ARCH-s3's three holes)

C1b, C6b and C14 change three definitions, so each carries a planted BAD and GOOD pair (`a3_payload_any_spelling_*`,
`a3_family_lead_homing_*`, `a3_payload_annotated_param_*`; the family pair has a redundant-override NULL) and
a red-team attempt (16, 17, 18). C1b and C14 read an annotation through one unwrapper, `annotation_members`, after
#2293's review found C14 taking apart fewer spellings than C1b; `a3_payload_annotated_param_spelling_*`, 16b and 16c
pin the two it missed. Only those new cases entered `expected.json`: no recorded verdict moved, no weight
perturbation moves one, and the corpus vectors re-measured for `untyped_payload_keys` and `family_orphan_overrides`
are byte-identical (`calibrate.py --measure-corpus --only-metric untyped_payload_keys,family_orphan_overrides`).
`ARCHSCORE_ABLATE=C14`, `C1b` or `C6b` reopens its own attempt (it reads IMPROVES) and leaves the other two closed.
The cases need the pin to hold no instance, so `controls.py`'s `on` names the case an arm is applied on top of.

### What R10-FLY-ARCHSCORE-STMT-PACKING moved (C25)

`coord_footprint` charged a packed statement once, whatever it bound. C25 reads each as the plain statements it spells, so
the untouched tree reads higher (the stored corpus re-measured with `calibrate.py --measure-corpus --only-metric footprint`)
and a packed change reads as its plain one. No corpus verdict moved. One planted verdict did:
`a1_G2_dedupe` (GOOD) reads IMPROVES, not NULL, because the replay block it removes holds `wind_speed, precipitation =
self._current_weather()`, a packed unpack the old count read as one statement. Siblings enumerated: the shapes in the C25 row;
`for a, b in x` and a lone destructuring `a, b = pair` are one operation on one value, and read by arity (`pair` is two),
as the plain `a = pair[0]` would. `ARCHSCORE_ABLATE=C25` reopens attempts 48-54 (each reads IMPROVES; deleting `_units` fails
five of the checks in `tests/arch_score.py`).

Round 1 review of the first cut found it open at the for-target (a loop over a one-element literal), at nested pairs, and
over-counting: a single target bound to a display was charged once per element (`x = [1, 2, 3]` read 3). The rule now is that a
real unpack (tuple target against a tuple value or a non-display value) is charged per name, and a display bound to one target
is one statement. On #3185 (cc67aa45 against d7582ed4) the base instrument read packed +0.0042 / plain +0.0030; this one reads
packed +0.0069 / plain +0.0075 (footprint 2513 -> 2501 against 2500), the same within one statement.

Round 2 review (c8204eb8): the conditional tree was followed through `orelse` only, so `(a if q else b) if p else c` read one
against the five of its nested if/else (attempt 54, IMPROVES +0.0022 before the repair, NULL after); a starred target
(`a, *b = e1, e2, e3`) read one more than its plain spelling. Both are fixed in `footprint._chain` and `_bound`.
### What R10-STRUCTURE-BLIND moved (D7-s1-01, D7-s3-01)

`tests/structure.py`'s dead-member census resolves a load's receiver (`ReceiverTypes`), so a member
whose every load is on a receiver the source types to another class is dead rather than kept by a
shared name. `dead_members` is the leaf this change moves, on 85 of the 87 stored trees
(`calibrate.py --measure-corpus --jobs 4`; the section above records the leaf R10-ARCHSCORE-COVERAGE
part 2 moves, and the two are the corpus's whole delta). No corpus verdict moved.

One planted verdict did, and it retires a row of the table below. `a3_dead_by_reachability_fix` (GOOD)
read NULL because the census kept its deleted member alive behind a same-named member of another class
on an untyped receiver -- the row recorded that as "its documented residual". With the receiver typed it
reads IMPROVES, which is the fix the case is, and the pre-study's own reading.

### What R10-ARCHSCORE-COVERAGE part 2 moved (the hub census: C15, C16)

C16 makes every stored corpus vector's `hub_solve_writes` count the event callbacks' writes: +3 on 74 corpus trees,
+2 on 11 and +0 on 2 (`calibrate.py --measure-corpus --only-metric hub_solve_writes,shared_inplace_writes,footprint`;
`shared_inplace_writes` and `coord_footprint` re-measured byte-identical). Today's tree reads 38 -> 41, the three
event writes `tests/arch_score_head.py` now lists as producers. C15 moves no corpus or today's value: main spells
every hub handle as a path. It closes the spellings the next refactor would use (attempt 19), and ARCH2-s1's
`census_probe.py --tree proto` reads all three of its blind spellings as seen. Each counter carries a planted BAD and
GOOD pair (`a3_hub_reader_*`, `a3_hub_event_write_*`) and an attempt; `ARCHSCORE_ABLATE=C15` or `C16` reopens its own.

### What R10-ARCHSCORE-COVERAGE part 3 moved (layering: `layer_violations`, `private_cross_module`)

The first definition, modules bound to a boundary by import or reach, was calibrated first and dropped: it
read four GOOD corpus decompositions (`ca937daa`, `69781076`, `ec263d82`, `33cedffa`) as WORSENS, because a module
extracted from the glue that imports Home Assistant is one more bound module. Under the layer rule a glue
module extracted from the glue is glue, and no recorded corpus verdict moves (`calibrate.py --stored-only`
after `--measure-corpus --only-metric layering`). `56cb0027` (GOOD, already WORSENS on `duplication_copies`)
also rises on `layer_violations`: its unit read made `price_model`, a pure module, reach Home Assistant through
`inputs`.

Round-1 review (`#2320`) found the rule's residual was wider than the sentence claimed, and the four seams it
named are closed here, each with its attempt: the `else` of `if TYPE_CHECKING:` (24), which runs; `if not
TYPE_CHECKING:` (25), true away from a type checker; a constant-name `importlib.import_module` (26), relative and
anchored on `__package__` too; and the absolute self-import `from <pkg>.m import _x` (27). All four read IMPROVES
against the round-1 instrument and NULL against this one, so the property is the census's, not the plant's. The
guard itself is now read as the whole of a positive `if TYPE_CHECKING:` `body`, no more: `_type_checking_guard`
in `metrics/common.py` takes the bare sentinel, and a `TYPE_CHECKING` the module rebinds is not typing's, so the
branch runs and its imports count. `a3_layer_violations_null` carries an annotation-only `if TYPE_CHECKING:`
import of the optimizer on `drift.py` so the exclusion is measured in both directions: with the exclusion read it
is NULL, with it ignored the pure module gains the solver and the case reads WORSENS.

Round-2 review (`#2320`) found that four seams are one class, not four: the rule's own document follows an
absolute self-import, a module binding and a constant-name dynamic import, and the round-2 repair handled one
spelling of each -- `from <pkg>.m import _x`, a relative module binding, a positional `import_module`. The three
further spellings are closed here, an attempt each, each reading IMPROVES against the round-2 head and NULL
against this one: `import <pkg>.m as _o` and the full dotted read off `import <pkg>.m`, whose statement the
graph reached for no edge and whose binding no `modalias` held (28, 29); the module binding an absolute
from-import `from <pkg> import optimizer as _o` makes, which `Pkg.imports` files as an external name (30); and
`import_module(name=".optimizer", package=__package__)`, the same call with its first parameter passed by its
own name (31). `graph` now builds every module binding from the statements it runs -- relative, absolute
from-import, plain dotted -- and resolves a private read through the dotted path that binding roots, so the
spelling is not enumerated anywhere. The census in the same pull request counted both absolute self-import forms
under one counter and planted only the `from` one, so a corpus tree carrying the dotted spelling would have read
as covered; the counters are now per form and the planted precondition tree carries each.

Round-3 review (`#2320`) found the predicate's domain rather than a missing arm: `_self_module` accepted
`SELF` and `SELF.*` and returned `None` for a strict PREFIX of the package, so an import of
`custom_components` -- the namespace the package is nested in -- took no edge, rooted no binding, and kept
the solver reach, reading `IMPROVES dS +0.5849` with `layer_violations 3 -> 2` as its larger term. Round 3
had added the descendant direction (`import <pkg>.m`) only; the ancestor is the same statement family. One
predicate answers both now: `_relative`, `_namespaced` and `_pkg_module` compare a dotted name with `SELF`
at a dot boundary, and a private read that resolves to a module takes that module's EDGE as well as its
crossing -- which is what an ancestor import needs, since the statement alone loads no module of ours. The
receiver of a read resolves through attribute chains and through `getattr` chains, so
`getattr(getattr(_cc, "heatpump_optimizer"), "optimizer")._x` (36) is the same arm as
`_cc.heatpump_optimizer.optimizer._x` (32), and a name held by a module-level string constant is
statically readable, so `_MOD = ".optimizer"` with `import_module(_MOD, __package__)._x` (37) is the
constant-name call it spells. Six attempts, 32 to 37, read IMPROVES against the round-3 head and NULL or
WORSENS here. The boundary is stated rather than implied: a reach is followed when the dotted name is the
package, a path below it, or a strict dot-boundary PREFIX of it.

Round-4 review (`#2320`) found the edge the ancestor statement needs was taken only by the PRIVATE-read arm:
`_private(n.attr)` guarded the arm that gives an ancestor import its edge, so re-spelling a PUBLIC
higher-layer import through the ancestor (`price_model.py`'s `normalize_price_per_kwh`,
`disinfection.py`'s `parse_bool` and `UNBOUNDED`) kept the reach and dropped `layer_violations`
(attempts 38, 39). The edge is now a read's own, public or private; only the CROSSING stays private-only,
which is the one thing C18 prices. The reviewer's own probe measured why the guard cannot simply be
dropped -- every intermediate node of a dotted chain then takes an edge, so `rt_32` to `rt_35` read
WORSENS -- and the rule is that the edge lands once, on the node the chain ENDS on (`_ends_chain`).
`_module_const` read `ast.Assign` only, so the same module-level string constant written with its type
(`_MOD: str = ".optimizer"`) was refused by the resolver rather than by the model; it reads either spelling
now (attempt 40).

Round-5 review (`#2320`) found the chain-end test read from the wrong end when a chain walks ON past the
module: `_cc.<pkg>.optimizer._utc_step_starts.__call__(..)` names `optimizer` four segments down, and the
outermost receiver resolves to a function, so the edge was taken only where the outermost node resolved.
`_reached` now searches the chain OUTSIDE IN and returns the module the first receiver resolves to, with
the name read off it, so a chain that continues past the module is the same arm (attempt 41).

### What R10-ARCHSCORE-COVERAGE part 4 moved (the card, and literal specs)

The #2373 round-1 review planted three moves that read IMPROVES with nothing improved, and each is closed
here with its attempt: three copies of a selector reading a bound from their own module constants (42b,
C21 now folds a module constant bound once to a literal, its own module's or one imported by name), the
same copies passing their positionals by keyword (42c, C20 binds a positional of an in-package callee to
its parameter), and `void <n>;` after every second card `const`/`let` (44b, C22 drops a statement of
literals, read identifiers and pure operators before windowing). Each read IMPROVES against the round-1
instrument and reads NULL here; the counter's ablation reopens it.
