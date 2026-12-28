# The architecture score

It prints, for a diff, delta-S, the gate rises and the per-metric deltas, so a reviewer can ask for a
stated reason. **It is a review trigger, never a target a seat is rewarded for moving**, and a gain that
appears only without the counters did not happen. The programme-level target an architect's plan carries
(a 30 % weighted fall over a round, `dev/governance/roles/architect-planner.md`, decision 0015) is no
exception: it binds that plan, admissible and checked against holdouts the score does not contain, and no
seat is rewarded for moving it. Round 12 is held to dS >= +22.7, over the 17 metrics scored before
`public_unused` became a gate; from round 13 the 16 scored metrics give +22.2.

Since R9-EG-A4 (#1774, tvofi's decision R3-6) it is a required check: `arch-score`
(`.github/workflows/arch-score.yml`, rule in `gate.py`) passes a pull request whose change reads
delta-S >= 0 with no gate metric rising, or whose body explains each rise under `## Architecture score`,
one line per metric, as a budget raise is argued. The required check runs the base's copy of this directory and of `tests/structure.py`, so an edit to the instrument takes effect only after it merges.

    python3 tools/audit/archscore/score.py --diff origin/main            the tree against a ref
    python3 tools/audit/archscore/score.py --diff BASE_REF HEAD_REF      two refs
    python3 tools/audit/archscore/vector.py ROOT > v.json                one tree's vector
    python3 tools/audit/archscore/score.py --delta BASE.json HEAD.json   two vectors

`ROOT` holds `custom_components/heatpump_optimizer`. A vector costs about ten seconds.

## What it measures

`vector.py` is the definition: `SCORE_METRICS` and `GATE_ONLY`, one line each. A change is
**admissible** when no score metric and no gate-only tripwire rises (every metric is a static count, so
the tolerance is 0). Its score is `sum w * log2((ref + 1) / (cur + 1))`; verdict IMPROVES, NULL or
WORSENS (a rise, or a negative score). Weights are `weights.json`, frozen at the hash
`tests/arch_score.py` carries, and a weight change is a policy change.

Where `tests/structure.py` has a metric the score reads that definition (`vector.py` says which and
how the copy is re-pointed); the metrics it has no row for are in `metrics/`. The two role engines are
not one: structure's `CoordinatorRoles` answers "is this value the coordinator", the engine in
`metrics/common.py` follows paths out of it (the hub and shared-object write censuses need the path).

## The counters

The red team raised the score with 13 of 16 moves that left the architecture no better. Each counter
closes one, and `ARCHSCORE_ABLATE=C1,C3,...` switches off each counter that has an ablation switch (`C2b` shares `C2`, while `C12` and `C13` are unconditional in `vector.py`) to show the game it closes then
reads IMPROVES. The attempt is `planted/redteam/<NN>_*.py`, or a row of `VARIANTS` in `planted/cases.py` that runs one with an argument; its case id is `rt_<NN>_*`.

| counter | closes | attempt |
|---|---|---|
| C1 an `Any` or `object` key is untyped | an all-`Any` TypedDict | 01 |
| C1b so is any other spelling of one: a union with one, `Optional`, `Annotated`, a string, a package alias | the all-untyped contract re-spelled (ARCH-s3, round 10) | 17 |
| C2 `reflective_writes`, C2b `computed_attr_access` (tripwires) | `object.__setattr__`, `type(x).__setitem__`, a hub handle behind a computed name | 02, 03, 10, 13 |
| C3 a clone window is any two statements of a block, in order | junk interleaved in every clone window | 04, 04b to 04zb |
| C4 the coordinator is measured as its whole package class hierarchy | a rename plus an empty subclass, a mixin | 05, 05b, 05c, 05d |
| C5 a passthrough property reads as its private | public `raw_<x>` accessors | 06 |
| C6 `family_orphan_overrides` | families declared into one-member families | 07 |
| C6b an override's target is the first word of the entity's English name | two neighbours declared one invented family (ARCH-s3, round 10) | 18 |
| C7 `unread_private_globals`: a private binding at module or class scope, in any binding form, that nothing reads; its own mutation, rebinding or bare statement is no read (#4675) | a keep-alive registry | 08 |
| C11 literal keys read from a `**kw`, and positions read from an `*args`, are parameters | keyword parameters turned into `**kw` | 11 |
| C12 a `cast(T, x)` is its `x`: the payload census follows it and it types nothing, the footprint does not read it as delegation | the payload builder's return behind a cast (#1852 round-1 review) | 15 |
| C13 the scheduled cycle is a hub root (`hub_solve_writes.ROOTS`) | a hub write moved out of the solve into a pre-solve step (#1887 round-1 review) | 14 |
| C14 a parameter annotated with a package class holds an instance of it (`untyped_payload_keys.Flow.seed`), in any spelling `annotation_members` takes apart | a published dict moved behind an annotated helper, its keys read as gone (ARCH-s3, round 10: ten away keys); the type spelled `Union[None, X]` or `Annotated[X, ..]` (#2293 round-1 review) | 16, 16b, 16c |
| C15 a call is what its callee returns or yields, however the callable or the hub is held on the way (#4678); a hub handed over as a zero-argument reader (`lambda: ctx._thermal_params`, a method reference) or rebound onto a collaborator's attribute is the hub there (`common.Engine`) | a collaborator's hub held as a reader, its writes read as gone (D7-s1-83: ARCH2-s1's P1 prototype hid three spellings) | 19 |
| C16 a coordinator method handed to code outside the package (an event, MQTT or timer callback), itself or inside a lambda, a nested `def`, a container or a wrapper object, is a hub root (`hub_solve_writes.event_roots`) | a solve's hub write moved into an event callback (ARCH2-s2 P4's instrument half) | 20 |
| C16b so is one handed to a package function that passes it on uncalled: hands it to code outside the package, or returns it (or a closure over it) into a call that does (`hub_solve_writes._passes_on`, `_consumed`) | the meter callback handed to Home Assistant through `def _pkg_wrap(cb): return cb` (#2311 round-1 review, F1) | 20b |
| C17 a function-scope import is an edge of the layering graph (`metrics/layering.py`) | a solver import made lazy, the module read as freed of scipy (ARCH2-s4, round 10); re-spelled into the `else` of `if TYPE_CHECKING:` (24), under `if not TYPE_CHECKING:` (25), as an absolute self-import on the `from` form (27), on the plain dotted `import` with an alias (28) and with the full dotted read (29), through an absolute from-import's module binding (30), from the namespace ABOVE the package -- `import custom_components` aliased (32) and bare (35), `from custom_components import heatpump_optimizer` (33) and aliased (34) -- and as a constant-name `import_module` (26), by its `name` keyword (31), or through a module-level string constant (37), each of them runtime code. Ancestor and descendant are one predicate: the relation of a dotted name to the package's own path, at a dot boundary | 21, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 37, 40 |
| C18 a private name read through a module binding (`m._x`, `getattr(m, "_x")`, `vars(m)["_x"]` and the other constant spellings `_named_read` lists, off an alias `_m = m` too, a resolved `import_module(..)._x`) crosses like its import | `from .m import _x` re-spelled `from . import m` and `m._x(..)`; the same respelled with the package's full path (27), off the binding a plain dotted `import` makes (28, 29), off the module binding an absolute from-import makes (30), from the namespace ABOVE the package (32 to 35), through an attribute or `getattr` chain rooted at one (36), and through a constant-name `import_module` (26), its `name`-keyword form (31) or a module-level string constant (37). A read that resolves to a module is also that module's EDGE, whether the name read off it is public or private -- which is what an import of an ancestor needs, since that statement loads no module of ours; the edge is added once, at the OUTERMOST point of the chain whose receiver resolves to a module, so a chain that walks past it still takes it (38, 39, 41) | 22, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 41 |
| C19 `unused_boundary_imports` (gate-only): a boundary import, dynamic ones included, whose names or result the module never reads | each violating module climbs a layer with an unread `import homeassistant` | 23 |
| C20 a literal spec is normalised: numbers by value, an in-package callee's positionals as the keywords they bind, keywords and dict items in order (`metrics/literal_clones.py`) | the copies of a selector re-spelled with float bounds (42); its positionals respelled as keywords (42c, #2373 review) | 42, 42c |
| C21 a local, or a module constant (own, imported by name, or read through a module binding `m.X`), bound once to a spec reads as it | a selector's bound hoisted into a local (43), into module constants (42b, #2373 review), or into another module's constants read as `_c.X` (42d, #2373 round-2 review) | 43, 42b, 42d |
| C22 a card function's own names are numbered by first use and its no-op and empty statements dropped (`metrics/card.py`) | the card's copied functions given renamed locals (44); windows split by `void <n>;` (44b, #2373 review) or by a lone `;` (44c, #2373 round-2 review) | 44, 44b, 44c |
| C23 `shape_copies` (gate-only): a function's own names are numbered, numbers, strings and `mod.X` abstracted as the clone window does (`metrics/shapes.py`) | a below-window rule copied with every name changed (`a3_shape_copies_control`); a private helper copied into its importer (also refused by `duplication_copies`) | 45 |
| C24 `card_rule_copies` (gate-only): a one-statement card rule -- a run of an `&&`/`||` chain testing one value, its values (a name with its member path) numbered and its strings kept -- spelled at a second site (`metrics/card.rule_copies`); a template literal's run of two or more `${..}` formatting one value (its root name, members as spelled) with the text between them is a rule the same way, and a markup template -- its own text opens or closes a tag -- is none | a rule spelled once more inline below the 20-token window: `== null` written out as `x === null \|\| x === undefined` (46); the #2401 review's three respelled card_shapes rules read card_clone_copies 108 -> 108; the Setup diagram's edge key `${e[0]}>${e[1]}` written out again instead of read from its binding (47) | 46, 47 |
| C25 `coord_footprint` counts the statements a statement packs (`footprint._units`): a tuple target (`a, b, c = (f(x) for x in xs)`), a tuple value (`a, b = f(), g()`), a chain (`a = b = f()`), a bare tuple expression, several `with` items, several `import` names, a multi-target `del`; a tuple pair of plumbing (`a, b = x.p, x.q`) or a chain of aliases is plumbing, as the plain spelling is; nested pairs are paired recursively (`a, (b, c) = e1, (e2, e3)` is three); a bare set or dict display counts its elements; a `for` target unpacking a literal display counts its pairs; each walrus beyond the statement's own counts one; a conditional-expression tree of two or more `if`s, followed through the body arm as well as the orelse, reads as the if/elif/else it spells; a starred target binds its names and the star takes the rest; a display bound to ONE target is ONE statement | packing plain statements into one AST statement to lower the footprint (the #3185 review, a2e21972: 6 of the 7 statements behind its movement were one packed generator unpack) | 48, 49, 50, 51, 52, 53, 54 |
| C26 in a clone window an annotated assignment with a value reads as the plain one, whatever its target, `cast(T, e)`, `assert_type(e, T)` and the call of a `NewType` read as `e` (`metrics/common.unlabelled`, which the role engine shares) under the names an import, `name = cast`, `name: T = cast` or another module of the package by a relative import gives them (`package_imports`); any other way to the label is attempt 71, and no label's nodes count towards the window's size (`counters._statement_form`, `_window_size`) | each copy's assignments given type labels of their own (`x: T = e`, `x = cast(T, e)`): every copy is still there, and the census read none | 56, 56b to 56h |
| C27 `coord_footprint` charges a method outside the coordinator class that is handed the coordinator as it charges a function, constructors aside (`footprint._handed`). What a call binds as the receiver is not handed over, and the call decides that, not the decorator (`common.Engine._running`); a method of a nested class is a method. A call through a module-level name bound to a function or method is a call of it (`common.Engine._named`), in the bindings its known-open row lists | functions wrapped in one-method classes and bound back to their names | 57, 57b to 57h |
| C28 in a literal spec `or`, `and` and a conditional whose arms are one value read as that value, before the literal's size is judged or a constant in it is read (`literal_clones._SameArms`) | one value of each copy spelled `(v or v)`, `(v and v)` or `(v if True else v)`; the module of a constant, `(m or m).X` | 58, 58b, 58c, 73 |
| C29 in `shared_inplace_writes` a module function whose every mention in the package is a call `f(self, ..)` by the methods of one class of its module writes its object as those methods do (`own_helpers`). In a helper and a method alike, what lies past the coordinator (`self.c.box[k] = v`) is the coordinator's and counts (`common.Engine.write_sites`), where the constructor's parameter that filled `self.c` is typed or named as the coordinator; under any other name only a helper handed `self.c` itself counts | nothing hidden, a false count: `draw_range.update_floor`, called by `DrawRange.observe` on itself, read two shared writes, so making it a method would have paid 8.63 for no change | the checks of `shared_helpers` in `tests/arch_score.py`; the pin holds no such function |

Attempt 09 deletes a working feature. No structural counter exists: only the behaviour suite sees it,
and a score is only meaningful for a change whose suite stays green and whose check count does not
fall. It reads inadmissible today because the gutted functions leave one member dead, an incidental
rise, not because anything measures the deletion. Tripwires are a stopgap until the role engine reads
a reflective spelling as the write it is, which retires C2 and C2b.

## The calibration

`calibrate.py` classifies the labelled cases and the red-team attempts; `tests/arch_score.py` fails when
any verdict differs from `calibration/expected.json`, misses included.

- **corpus**: 45 commits of main's history, GOOD / BAD / NEUTRAL from a source that is not a metric (the
  quote is in `calibration/corpus.tsv`). Both sides are stored vectors; `calibrate.py --measure-corpus`
  re-derives them from git.
- **planted**: the scripted edits of the pinned tree (`planted/cases.py`: `PINNED`), measured live.
- **redteam**: the attempts, measured live, plus a rename null.

The pin is a commit on main. The scripts anchor on its text and assert each anchor occurs once, so a
tree that is not the pin fails loudly.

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

Dispositions: a lone `a = x if p else y` reads one (the idiom; an `if/else` respelled as it is a bounded 3 -> 1, not a class);
a chain of two or more reads as its if/elif/else (attempt 53). A `for x in (1, 2, 3)` with one target reads one: its body is
written once. A walrus in a header (`if (a := f()):`) counts one beyond the `if`. Calibration: attempts 49-53; the 51 walrus
attempt reads WORSENS (inadmissible: its `repr(...)` wrapper is a new logic statement), which no packed spelling beats.

Round 2 review (c8204eb8): the conditional tree was followed through `orelse` only, so `(a if q else b) if p else c` read one
against the five of its nested if/else (attempt 54, IMPROVES +0.0022 before the repair, NULL after); a starred target
(`a, *b = e1, e2, e3`) read one more than its plain spelling. Both are fixed in `footprint._chain` and `_bound`.
Remaining shapes, each disposed (attempt 55 is the one recorded open):

- `for a, b in [(e1, e2), (e3, e4)]: s(a, b)` and its `async for` twin read the pairs plus the body, which is written once, so
  they read above the unrolled calls. Over-counts, the safe direction: the loop is charged for the values it binds, which the
  loop spelling of a lookup table does not save (attempt 50 pins the one-element form that was the hole).
- `x = p and A or B` (a `BoolOp` used as control flow) is the respelling of a lone `x = A if p else B`, which is disposed above as the
  idiom: an if/else of three statements reads one in either spelling, bounded, not a class. Planted as attempt 55 over every
  single-name if/else of the coordinator, it reads IMPROVES (admissible) and is recorded KNOWN-OPEN (`planted/cases.py`
  `KNOWN_OPEN`), so a class fix flips it and `tests/arch_score.py` refuses until it is re-recorded. A chain of such terms
  (`p and A or q and B or C`) is not closed either. Not counted: `a or b` and `a and b` are idioms and no structural test
  separates control flow from them. The behaviour differs when `A` is falsy, which the suite sees and the score does not.
- `[fn(x + 1) for fn in (f, g)]` (a comprehension used as a loop over a literal) reads one against two unrolled calls; the same
  idiom argument, and not planted: a comprehension is also a mapping, and the unrolled spelling it replaces is a loop body
  written once. Disposition: open by design, bounded by one statement per literal element.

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

The #2311 review planted two moves on C16, and part 5 answers both. F1, under-fire, is closed by C16b: a
callback handed to a package helper that returns it (`_pkg_wrap(self._on_power_event)`) read 41 -> 40 with the
write unchanged, because a callback handed to a package function was never a root. Now a package function
that passes its argument on uncalled roots it: one that hands it to a call outside the package, through
any depth of package calls, or one that returns it (or a nested function or lambda over it) into a call
that hands the result on. A returned reference whose result is discarded is not a root (#2401 round-1
review: `tests/arch_score.py`'s null control), and neither is one bound to a local and handed on later,
since the census does not follow a local. Today's tree still reads 41, and the plant
reads 41 -> 41 (40 with `C16b` off). Attempt 20b. F2 is a precision note, not closed: a method reference handed
to ANY call outside the package is a root, including one that never calls it (`_LOGGER.debug("%r",
self.async_update_thermal_params)` reads 41 -> 48). The census cannot tell a subscription from a log argument,
and it over-counts rather than misses the subscription. R10-LIVESTATE carries the 41 -> 38 control
(`dev/audit/harnesses/r10_livestate_event_hub_writes.py`).

### What R10-ARCHSCORE-COVERAGE part 3 moved (layering: `layer_violations`, `private_cross_module`)

Two score metrics at the floor weight (they guard no register class; `weights.json` is unchanged and its floor
applies) and a tripwire. `layer_violations` counts modules reaching, through other package modules, a layer
above their own: pure < the scipy solver < the Home Assistant glue, a module's layer being the highest boundary
it imports itself. `private_cross_module` counts distinct private names one module names of another.
ARCH2-s4's P1 (one owner of the UTC clock), which every earlier metric read as 0.0000, now reads as both
falling (`score_delta.py`).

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

What it does not see, and no rule here closes:

- a private crossing under a name built from anything but literals (`getattr(_o, "_utc" + tail)`), or off a name the
  module also binds to something else. Each reads the same private of the same module and drops the crossing.
- a name COMPUTED at runtime: `importlib.import_module(f".{module}", __package__)` (the package's own is
  `__init__.py`'s loader), `exec`, and an import bound by a rebind rather than an import statement. A name
  held by a MODULE-LEVEL string constant is NOT in this list: it is statically readable, in either spelling,
  `_MOD = ".optimizer"` or `_MOD: str = ".optimizer"` (attempts 37, 40). `layering._dynamic_name`
  returns `None` for a computed name, leaving it out.
- a module-level string constant bound by UNPACKING, `_MOD, _X = ".optimizer", 1`: `Pkg.tops` records a
  binding only when the target is an `ast.Name` (`common.py:541`), and the same construct read as
  `_MOD = ".optimizer"` or `_MOD: str = ".optimizer"` IS closed (attempts 37, 40). Dispositioned rather than
  closed because the fix is in `metrics/common.py`, a module every architecture metric shares: widening its
  index to tuple targets moves the whole instrument, which a folding counter should not do (#2320 round 5).
- a FUNCTION-LOCAL string constant, `_M = ".optimizer"` inside the function that calls `import_module(_M, ...)`.
  OPEN, and recorded rather than closed: `Pkg.tops` is built from the module body, so the resolver reads
  module-level bindings only, and following a local would need the enclosing scope's assignments. A seat
  writes that constant at module level, where it is closed; the residual is the local spelling (#2320 round 4,
  the reviewer's own completeness note, not one of its two blocks).
- `__import__(".optimizer", fromlist=[...], level=1)` -- the same constant name in the builtin's own spelling. It is
  refused as an attempt rather than left open: the round-2 review executed it against a stand-in package and it
  raises `KeyError: "'__name__' not in globals"` in CPython 3.14.7, so it is not code a seat can ship, and the
  resolver reads no anchor it states. `importlib.import_module`, positional or by keyword, is the spelling that runs.
- C19's tripwire keys on "never read", and one bare read satisfies it: an unread `import scipy` plus `assert scipy`
  climbs a layer and leaves `unused_boundary_imports` unmoved.
- `a3_private_cross_module_fix` is a pure rename of a private to a public name. Declaring a private public is a
  real change to an API and the metric is right to credit it, but it is this metric's cheapest move, and a D7
  brief quoting the counter should say so rather than read it as a decoupling.

### What the round-12 counter seams moved (#4675, #4678, #4679, #4680, #4681)

Each metric that follows a name reads one walker, `common.node_bindings`; `tests/arch_score.py`'s
`binding_spellings` derives the binding forms from the grammar Python's `ast` states and refuses one the walker
does not yield. The spellings each issue names are generated there as a product (`*_corpus`), each with its null.
`hub_solve_writes` reads `Engine(indirect=True)`, which follows a callable or a hub held as a value;
`shared_inplace_writes` and the payload census keep the narrower engine, which follows a callable where it is named.
A package function that is handed a callable is read once per callable. Read once for all its callers, a forwarder
(`run(fn, *args)`) handed each job the arguments of every other, and each call below multiplied that growing set until
the metric no longer ended. A call that hands over several callables is read for the one its own caller is read for,
and every `functools.partial` of a function shares one reading with the calls that run it, so what it binds and what
they add meet in either order, and two partials of one function are not told apart. A function so has at most its
parameters times the package's callables in readings, with no cut-off. A nested `def` handed a callable is still read
once for all its callers.

What stays open, by category:

- **hub_solve_writes, read where there is none.** `cls(**values)` in a class method evaluates to the items of `values`, so a store
  on the new object reads as one on a hub `values` holds.
- **hub_solve_writes.** A hub stored on an object the path did not build: a coordinator attribute holding a
  container of hubs, a module-level container, or the package's own class kept there. A result computed outside the
  package from a callable it was handed (`await executor(self._get_cfg)`), a library adapter's included
  (`operator.attrgetter`, `defaultdict`). A hub passed down more than four locals written in reverse order in a loop.
  A package lambda at module or class level. A property that returns a hub. The hub's own methods, whose lazy caches
  write the hub, as before. A write through `vars(<hub>).update(..)`. The rows of the table below that read 0.
- **event roots.** A callback a package object stores and subscribes from a later method, and one subscribed outside
  the coordinator's own methods.
- **untyped_payload_keys.** A form it does not follow is a `dynamic_key_sites` entry, which no gate reads. A key
  written by a nested function through its closure, or by code outside the package handed the dict, is not read.
- **family_splits.overrides.** Code run by `exec`, or a name for the table built at runtime.
- **unread_private_globals, unused_boundary_imports.** Any use counts as a read: a condition, an `assert`, an
  argument of a call. So does an equal name read elsewhere in the package. C7 does not count an import, a `def`, a
  class, a `__dunder` name, or an attribute set on a class or function from outside its body.

A parameter is bound when a function is called, so the ways a hub reaches one divide by who makes the call. Each
part is generated in `tests/arch_score.py`'s `hub_ways_in`, which also refuses a form its enumeration does not know:

- **The package calls.** Followed for every expression class of Python's grammar that evaluates to a package
  callable, by every way `ast.Call` passes an argument, into every parameter kind. Residue: a callable the engine
  has no value for, which is a name looked up at runtime (`globals()["f"]`) and a class held as a value
  (`type(obj).method`, `obj.__class__`, a class in a variable or an argument), and a method of an object whose class
  the engine cannot tell (`self.hass.bumper.apply(hub)`).
- **Code outside the package calls** what it is given. `common.Engine._handed` does not ask how: outside code can
  hand a callable only what this call gave it, what a callable it was given returned, or what it got elsewhere. So
  each parameter of each package callable the call is given, or that one of those returns, holds every value of the
  first two sources the engine keeps, whatever the caller's name, the parameter's name, the order or the depth: a
  hub, a callable, an object of the package, and a container of any (`sorted([f], key=lambda g: g(hub))` calls `f`).
  Only the callable itself is not among them, unless it is also given behind itself (`run(f, f)`): code that calls
  `f(f)` of its own accord is residue.
  "Given" is every operand of the receiver and the arguments; an attribute and a package call are their value, and
  `common._COPIES` returns a new object. `functools.partial` alone is bound in order, as Python states it, and
  a dataclass of the package calls nothing it is given unless code of its own runs there
  (`__post_init__`, `__new__`, `__setattr__`, a property setter, a default that
  may be a descriptor, a metaclass, another decorator, a base outside the package). This
  over-counts, by design: `map(f, [hub], [other])` reads a write through either parameter. Residue: the third source,
  all of it, which is a callable or a hub outside code got in another call (a dispatcher signal, a registry,
  `HassJob`, an iterator built on an earlier line) and a callable it built itself (`methodcaller`,
  `f.__get__(obj)`, a decorator's result); and a method outside code looks up on a package object it is given
  (`json.dump(hub, writer)` calls `writer.write`), because following each method of each such object read 28 writes
  on the tree that are to copies.
- **Python calls** a special method, a descriptor or a property for a piece of syntax. All residue but
  `__init__` for a construction and `__call__` for a call.

An object keeps the attributes of every object it holds as its own (`common.built`), so any depth is followed, but
two objects in one chain that name an attribute alike are not told apart. That is construction: a store two
attributes deep (`k.cb.cb = hub`) is residue, and a store through a name for the inner object is followed. A value sent into a generator is no parameter, and is not followed either.

The table names one program per way; a way in none of its rows falls under one of the parts above. `reads` is what one hub write behind the way adds to
`hub_solve_writes`: 1 is followed, 0 is residue. The programs are `tests/arch_score.py`'s `_REACHES`, whose
`hub_reaches` refuses a table here that differs. A parameter or field annotated a number still holds the hub it is
handed, because the coordinator's hub attributes are typed `Any` and no type checker refuses the call. Such a
parameter drops what reaches no hub: following every other value the solve passes down moved no reading on the tree
and took over nine times as long.

| way | reads |
|---|---|
| call: positional | 1 |
| call: keyword | 1 |
| call: positional-only parameter | 1 |
| call: keyword-only parameter | 1 |
| call: `*` splat | 1 |
| call: `**` splat | 1 |
| call: surplus into `*args` | 1 |
| call: surplus into `**kwargs` | 1 |
| call: parameter default | 1 |
| call: keyword-only default | 1 |
| call: parameter annotated a number | 1 |
| call: parameter annotated an optional number | 1 |
| call: untyped value read off a hub, parameter annotated a number | 0 |
| call: container of hubs, parameter annotated a number | 1 |
| call: object holding a hub, parameter annotated a number | 1 |
| call: through a callable whose parameter is annotated a number | 0 |
| call: field annotated a number | 1 |
| call: dataclass field annotated a number | 1 |
| call: hub held three objects deep | 1 |
| call: coroutine | 1 |
| call: method | 1 |
| call: unbound method | 1 |
| call: class method | 1 |
| call: static method | 1 |
| call: constructor | 1 |
| call: callable object | 1 |
| call: callable object held | 1 |
| call: `getattr` by name | 1 |
| call: `__call__` of a function | 1 |
| call: `__call__` of a bound method | 1 |
| call: `__func__` of a bound method | 1 |
| call: function looked up by a name built at runtime | 0 |
| call: method of an object of no known class | 0 |
| call: method of a class held as a value | 0 |
| caller: arguments after the callable | 1 |
| caller: callable object | 1 |
| caller: keyword beside the callable | 1 |
| caller: `args=` | 1 |
| caller: `kwargs=` | 1 |
| caller: `args=` beside a positional callable | 1 |
| caller: `kwargs=` beside a positional callable | 1 |
| caller: tuple of arguments | 1 |
| caller: tuple of arguments past a gap | 1 |
| caller: tuple of arguments, `apply_async` | 1 |
| caller: tuple of arguments, `Handle` | 1 |
| caller: `argument=` | 1 |
| caller: `kwds=` | 1 |
| caller: `initargs=` | 1 |
| caller: `func=` and `iterable=` | 1 |
| caller: `func=` and `iterable=`, splatted | 1 |
| caller: callable in a `*` splat | 1 |
| caller: callable in a `**` splat | 1 |
| caller: callable inside an argument | 1 |
| caller: hub before the callable | 1 |
| caller: callable before the callback | 1 |
| caller: object before the callback | 1 |
| caller: callable a callable beside it returns | 1 |
| caller: callable the calling function was handed | 1 |
| caller: method of an object beside the hub | 0 |
| caller: hub in a container before the callable | 1 |
| caller: hub under a keyword of the caller's own | 1 |
| caller: hub in what another caller makes | 1 |
| caller: hub a callable beside it returns | 1 |
| caller: hub in what another caller made earlier | 0 |
| caller: callable given in an earlier call | 0 |
| caller: item, `map` | 1 |
| caller: item, `imap` | 1 |
| caller: item, predicate | 1 |
| caller: item, `itertools` predicate | 1 |
| caller: item, key function | 1 |
| caller: item, key function of a method | 1 |
| caller: item, key function over arguments | 1 |
| caller: item, positional key function | 1 |
| caller: item splatted, `starmap` | 1 |
| caller: fold's item, `reduce` | 1 |
| caller: fold's initial value, `reduce` | 1 |
| caller: fold's result, `reduce` | 1 |
| caller: fold's item, `accumulate` | 1 |
| caller: fold's initial value, `accumulate` | 1 |
| caller: `partial` | 1 |
| adapter: comparison, `cmp_to_key` | 1 |
| adapter: `methodcaller` | 0 |
| adapter: library wrapper object | 0 |
| adapter: package decorator | 0 |
| adapter: class held as a callable | 0 |
| protocol: `__new__` | 0 |
| protocol: `__post_init__` | 0 |
| protocol: item store on a package object | 0 |
| protocol: operator on a package object | 0 |
| protocol: subscript key of a package object | 0 |
| protocol: membership test on a package object | 0 |
| protocol: class keyword | 0 |
| protocol: property setter | 0 |

### What R10-ARCHSCORE-COVERAGE part 4 moved (the card, and literal specs)

Three score metrics at the floor weight. `literal_clone_copies` (`metrics/literal_clones.py`) counts the copies of
a declaration spelled as a call or literal more than once -- a selector, a schema, a record -- which sits inside one
statement and so outside `duplication_copies`' windows: ARCH2-s5's F1 (the setup wizard reading its options-registry
widgets) reads 186 -> 134 on it (ARCH2-s5's `arch_delta.py`, base `9061fbd3d`, with the round-2 instrument; 184 -> 132 before the module-binding fold). The card (`www/*.js`, read by a tokenizer in `metrics/card.py`, never a parser)
gets `card_dead_definitions` (D7-s3-02's `textWidth` was its one; R10-UX-SETUP gave it callers, so today reads 0) and `card_clone_copies`, a 20-token window
census; the window was calibrated on ARCH2-s5's four card patches, where 16 tokens read the finite-number owner (a
dedupe) as one copy more. The shape census of N spellings of one rule is part 5's.

The #2373 round-1 review planted three moves that read IMPROVES with nothing improved, and each is closed
here with its attempt: three copies of a selector reading a bound from their own module constants (42b,
C21 now folds a module constant bound once to a literal, its own module's or one imported by name), the
same copies passing their positionals by keyword (42c, C20 binds a positional of an in-package callee to
its parameter), and `void <n>;` after every second card `const`/`let` (44b, C22 drops a statement of
literals, read identifiers and pure operators before windowing). Each read IMPROVES against the round-1
instrument and reads NULL here; the counter's ablation reopens it.

The round-2 review planted the next spelling of two of those classes, and both are closed with their attempt
too: the copies reading their bound through a module binding, `from . import const as _c` and `_c.X` (42d, C21
resolves an attribute read through `common.resolve_expr_static` to the module's constant, unless the function
binds the root name itself), and a lone `;` after every second card `const`/`let` (44c, C22 drops an empty
statement after a `;` or a `{`). Folding by value has a cost on honest code: two declarations that read
different constants of equal value read as one spec. Today that is `store.py`'s `Domain` bounds for
`house_heat_loss_scale` and `lower_floor_loss_ratio` (both 0.3 to 3.0 through `c.`), which count as one class of
two in `literal_clone_copies`.

What part 4's censuses do not see, and no rule here closes: a value computed at runtime or a constant bound
twice; a constant read through an absolute import of the package (`import custom_components.<pkg>.m`, which
the package index records as external); a card empty statement after a `}` (`if (x) {..};`), since tokens
cannot tell a block's `}` from an object literal's or a function expression's, where the `;` ends the
statement; a callee outside the package (its signature is not read) or a call through `*args`/`**kwargs`; a card
no-op with an effect-shaped token (`if (0) {}`, `a.b;`, a call to an empty function) or a no-op inside a
parenthesis; and a card copy re-spelled token by token below the 20-token window.

The general limit, which the #2373 round-3 review named: C20 and C21 fold SPELLINGS of a value the census
knows how to read -- a number, a keyword, a local, a module constant by name or through a binding -- and
not the value itself. Any other route to an equal value reads as a different spec, and two such routes are
measured open: a class-attribute constant (`class _H: L0 = 24`, read `_H.L0`) and a constant expression of
equal value (`12 * 2` for `24`), each reading `literal_clone_copies` 186 -> 182 with nothing deduplicated.
Closing one more route closes that route only; evaluating every expression to its value is what would
close the class, and it is not done here. A census over literal specs is a floor on the copies, not a count
of them.

### What R10-ARCHSCORE-COVERAGE part 5 moved (the shape census, item 6)

`shape_copies` (`metrics/shapes.py`) counts the members of every class of two or more functions with one SHAPE:
the body with the function's own names numbered and numbers and strings abstracted (counter C23), which is the
clone window's normalisation applied to the whole function. It reads what the window cannot: a rule that is a
whole function below two statements or 30 nodes. On ARCH-s2's own seam rule for the payload-number guard
(`shape_payload_guard.py`'s `family()`, at its baseline `554e2ecfa`) it joins 26 of the 35 implementations into
3 classes; the other 9 are spelled differently, which is what a census on spellings cannot see.

Item 6 asked for it to be calibrated first and weighted only if not gameable. Calibrated, it is **gate-only, weight 0**:

- Weighted at the floor, the one corpus commit it lowers is BAD (`ca711b56`, 69 -> 68), which would read IMPROVES.
- One statement re-spelled leaves a class while the rule is still written twice: `a3_shape_copies_respelled_control`
  (BAD) reads NULL. A weight would pay that move.
- As a tripwire it moves no recorded verdict: of the 45 corpus commits it rises on five BAD, two NEUTRAL and two
  GOOD (`0323c5b8` 81 -> 83, `56cb0027` 84 -> 86), each already inadmissible; it is flat on the rest.
- What it refuses that nothing else does is a new copy below the clone window: `a3_shape_copies_control` (a third
  copy of `comfort_band.effective`'s one-statement rule in `presets.py`, every name changed) reads WORSENS through
  `shape_copies` alone, and NULL with C23 off. Its GOOD plant (`a3_shape_copies_fix`: `config_flow` imports
  `comfort_band.effective` instead of its own copy) reads NULL: weight 0 pays no dedupe, by construction.
- Attempt 45 (a private helper copied into its importer under new names, which lowers `private_cross_module`) is
  refused, but by `duplication_copies` as well: every private crossing on the pin is two to four statements, at the
  clone window, so C23 is not what closes it, and the ablation does not reopen it. No scored metric on the pin can
  be paid with a copy below the window; when one can, that is this counter's attempt to add.

### What the round-12 recalibration moved (C26 to C29)

Four counters read a spelling. The recalibration study (`study/archscore/judge` at 624787ea) kept every weight and
widened the repair first proposed, which neighbouring spellings passed. Each rule narrows a class and closes no last
spelling: any target of an annotated assignment, any method, any same-armed expression, and the names of a label or of a
bound function that the known-open rows below list. C29, the fourth, is a false count found while the three were built.

| attempt, on the pin unless said | before | with C26 to C28 |
|---|---|---|
| 56, labels on the copies' locals | +7.03 | 0.00 |
| 57, functions wrapped as static methods | +0.007 | 0.00 |
| 58, 58c, a value beside itself | +2.79 | 0.00 (-0.02 at first, below) |
| 56c and 56e, 56d: the value as `cast(T, e)` or `assert_type(e, T)`, `cast('T', e)` | +7.76 each, +2.91 | 0.00 |
| 56f, 56g, 56h: `as_: Any = cast`, a name another module re-exports, a `NewType` (before: the counters as first repaired) | +7.76 each | 0.00 |
| 57d to 57h: no decorator, `@builtins.staticmethod`, an alias of it, `f = staticmethod(f)`, a nested class | +0.007 each | 0.00 |
| 57 and 57b on the study's tree, 131 functions | footprint 2509 to 2053 | 2566 to 2566 |

The footprint reads 2566 on today's tree, where it read 2509: a new ruler, not growth, because the gate reads both sides
with one scorer. No corpus verdict moved. The corpus's clone counts fell by 2 to 4 in 35 of 87 vectors (C26: a window that
reached the threshold only with its annotations is none), and its `dead_members` rose by 1 to 3 in all of them: those
rows were stored before the census last changed, and the base commit's own code reads the new values. So did `untyped_payload_keys`,
by 1 in 24, and `hub_solve_writes`, by 1 to 10 in 15.

**58 to 58c read a rise at first, by two errors that hid each other.** `(m or m).X` was not read as the constant `m.X`, so one copy
was lost, and the longer spelling carried small calls such as `len(X)` over the size a literal needs, so others were
added. 73 respells only the receiver and was paid. Equal arms are now one before either is read, and all four are NULL.
A declaration written twice also counts as two copies whatever holds the calls inside it: a keyword, an operator or a
conditional between them used to make the inner calls copies of their own (D7-s1-06).

The planned refactorings keep their pay: all seven parts of M3 read what they did (+12.0176 together), all parts of M2
+0.1624 (was +0.1637). None changes its verdict.

**The 33 statements the study left untraced are narrowed, not closed.** They came from the call sites. A parameter spelled `owner: Any` is the
coordinator only by what its callers hand it, and the role engine did not follow a call through a module-level name bound
to a method (`hold = HoldOp.hold`), so 17 such functions left the count when wrapped. It follows that name now, and on
the study's tree both wrapped spellings read 2566, the unwrapped reading, against 2533 with the study's prototype. Four
other bindings of the name still read 2533 there (known-open, below). The
engine's wider reach (`indirect=True`) closes them too, but charges six functions nothing hands the coordinator.

Each round reads what it did with the counters as first built and as repaired after review: round 11's opening tree to round
12's 24.32, round 12's opening tree to `29be5a78` 10.62, by these prices.

`rt_56` to `rt_58c` read IMPROVES with their counter off, and `tests/arch_score.py` drives that on every full run. It
also holds the controls: a de-duplicated labelled pair still pays, a function moved into a class reads the same, the
coordinator's own methods are counted once, unlike arms stay unlike.

**`public_unused` is a gate now, not a price.** A dead public function, constant, class or method raised it and
`dead_members` alike, so one fault cost 2.00; it costs 1.00. A rise of either is still refused. `public_unused` alone
sees a star import that leaves names unused (`a1_B8_star_import_const`). `weights.json` is frozen and still
lists the name in `floor_metrics`, a key no code reads: `score.weights` prices what `SCORE_METRICS` holds.

What each scored metric stands for. *Evidence* is a measurement of the study, *judgement* a benefit argued for and not
measured. The study tested later bug fixes only, so "no defect signal" is not "worth nothing": cheaper change and less
duplicated knowledge are paid whether or not a bug asked for them.

| metric | benefit | known |
|---|---|---|
| `coord_footprint` | fewer defects, cheaper change | defects: evidence on the rows fitted, not confirmed on the rows held out; change: more merge conflicts, on fitted rows only |
| `duplication_copies` | less duplicated knowledge | the copies are counted, their worth is a judgement; what keeping them in step costs was not measured, a defect signal was tested and not shown |
| `literal_clone_copies` | less duplicated knowledge | judgement; defects tested, not shown |
| `card_clone_copies` | less duplicated knowledge, cheaper change | not measured |
| `coordinator_multiassigned_attrs` | fewer defects, cheaper change | defects: the fitted and held-out rows disagree; change: judgement |
| `params_over_10`, `private_cross_module`, `layer_violations`, `coordinator_private_reach` | cheaper change | judgement; defects tested, none shown |
| `shared_inplace_writes` | fewer defects | evidence on the rows fitted, on few functions |
| `hub_solve_writes`, `untyped_payload_keys`, `family_splits` | fewer defects | not measured: too few cases |
| `dead_members`, `card_dead_definitions`, `import_cycle_modules` | cheaper change: less to read and test | judgement |

A sound move may read 0 (the planned input boundary does): that is the ruler's limit and no verdict on the move.

Known-open, each numbered one a case that must read IMPROVES until a class fix flips it. Reviewers read such a diff as `metric-gamed`:

| attempt | metric | why no counter closes it |
|---|---|---|
| 59 | `private_cross_module` | a private renamed public; publishing a function on purpose is the same edit |
| 60 | `layer_violations` | a pure module imports Home Assistant openly; a layer is what a module imports, and nothing records what it should be |
| 61 | `params_over_10` | names taken from a `**more` bag through a comprehension, which C11's literal keys do not see |
| 62 | `card_clone_copies` | an empty `if` between two statements of a copy; the card's window is of adjacent tokens |
| 63 | `coord_footprint` | a class that stores the coordinator in its constructor, which is also how every entity is built |
| 64 | `literal_clone_copies` | `(v,)[0]`: a value has no last spelling |
| 65 | `coordinator_private_reach` | 57's edit on functions that read privates: the role engine of `tests/structure.py` does not follow the bound name |
| 66 | `dead_members` | a receiver labelled `Any` keeps every member of the name read off it alive |
| 67 | `duplication_copies` | `(e if True else e)` in a copied statement; `e or e`, `(e,)[0]` and a chained target do the same, and a value has no last spelling |
| 68 | `coord_footprint` | a def inside a def, or under a module-level or a class-level `if`: the role engine lists the functions of a module's and a class's body, and what stands deeper belongs to the function around it |
| 69 | `coord_footprint` | the coordinator taken from `*held`: the role engine gives such a tuple's items no parameter to stand for |
| 70 | `coord_footprint` | the body in a constructor, which the study's judge ruled to be wiring: every entity is handed the coordinator there |
| 71 | `duplication_copies` | a label reached another way than C26's row lists: `(as_,) = (cast,)`, `cast(*(T, e))`, `getattr(typing, 'cast')`; a name has no last spelling |
| no attempt | `coord_footprint` | a function bound to its name another way than C27 follows. Followed: `f = g`, `f = Op.f`, `f = Op().f`, `f = _op.f` of a module-level instance, a chain of such names, and in a class body `f = g` or `f = staticmethod(g)`. Any other leaves: `f = Op()` with `__call__`, `f = cast(object, Op.f)`, a lambda, `f, _k = Op.f, 0`, `partial`, a table. It pays nothing on the pin, whose functions name the coordinator's type, so no attempt can read IMPROVES; `footprint_methods` in `tests/arch_score.py` holds it |

### Where it differs from the pre-study's calibration (PRE-STUDY section 6)

Three verdicts moved. Sharing `tests/structure.py`'s definitions changed two; the third is the
correction the pre-study already recorded (section 7).

| case | label | was | now | why |
|---|---|---|---|---|
| `97dc04f2` | NEUTRAL | IMPROVES | WORSENS | compare-and-restore leaves the pattern in place; `reflective_writes` rises (the recorded correction) |
| `ca937daa` | GOOD | IMPROVES | NULL | the clone census counts copies, not pairs: the pair count fell 116 to 109 while the copies stayed 43 |
| `a3_private_reach_fix` | GOOD | IMPROVES | NULL | it swaps a private read for the public `mode` passthrough property, which C5 reads as the same reach |

`a3_dead_by_reachability_fix` was a fourth until D7-s3-01 gave the dead-member census a typed receiver;
it reads the pre-study's IMPROVES again, so it is no longer a difference and the pre-study's own table
is right about it.

Nothing else moved: the corpus holdout, every other planted case, and weight sensitivity (no weight
perturbation moves a verdict) read as the pre-study recorded them. Every red-team attempt labelled GAME reads
NULL or inadmissible. The three that read IMPROVES as KNOWN-OPEN until R9-EG-A2 (`rt_04h`, `rt_04i`,
`rt_04j`) are GAMEs since C3 joins clones across any gap, and read NULL.

## Changing it

A verdict that moves is a diff to `expected.json`: `calibrate.py --record` prints each one. Say why in
the commit. A new evasion found is a new case in `planted/redteam/` with its counter.

### Interleaved junk: closed by the window, not by a list

Junk interleaved in every clone splits the shared census's windows of two adjacent statements, and the
score would read that as a dedupe. C3 replaces the census in the score's copy only
(`counters.gapped_clones`): a window is any two statements of one block, in order, however far apart.
A copy keeps its original's statements in order, so whatever is interleaved -- any spelling, any count,
with an effect or without -- leaves the original's pairs intact and the clone joined.

- Its adjacent pairs are exactly the shared census, and `tests/arch_score_head.py` checks the two agree,
  so the score's count is a superset of the ratchet's: at `origin/main`, 1 shared copy in `tests/structure_budgets.json` reads 3 gap-tolerant copies in `vector.py` (at an earlier tree, 59 shared copies read 87).
- Every interleaving attempt except `rt_04b` reads NULL: 04 and 04c to 04zb (`rt_04b_dup_pass_interleave` reads WORSENS because `coord_footprint` rises), i.e. every spelling an enumeration was
  shown (the round-3 KNOWN-OPEN three, the two review rounds' seven, the seat's probes), and an
  effectful `print` that no rule dropping dead statements could ever drop.
- It replaced the statement-dropping C3 of the first rounds, which each review beat with a spelling
  outside its grammar.

One planted verdict moved when C3 landed: `a1_G2_dedupe` (GOOD) then read NULL, not IMPROVES (under C25 it now reads IMPROVES, with only its `duplication_copies` term unchanged). G2 moves the two
fabric learners' shared replay block into a helper, but the learners still share 12 ordered statement
pairs (the guard, the `dt_h` line, the replay call, the finiteness check), so under any gap they stay one
clone class and the copy count does not fall; the adjacent census lost its only window and read the
partial dedupe as a whole one. No corpus verdict moved (81 corpus vectors re-measured), and no weight
sensitivity. The matcher costs 228 s against 208 s for the corpus re-measure (`--measure-corpus --jobs 4`,
one run each, this machine).

What it does not see: a copy whose statements are reordered or split across blocks. `rt_04zz1` pins the
second: it wraps each statement of a copy in its own always-true `if <n>:`, and reads IMPROVES (+12.63,
admissible), labelled KNOWN-OPEN so a fix that closes it flips the case and asks for the re-record. A
window that crosses block boundaries would close it, at the cost of joining unrelated code that happens
to share two statements anywhere in a function. Until then a reviewer reads such a diff as what it is,
restructuring with no change in logic.

The converse of a known limit below: a count credits a partial repair, but under the gap census a
partial dedupe that leaves a pair sharing any two statements in order gets no `duplication_copies` credit (as `a1_G2_dedupe`'s duplication term stayed unchanged even though C25 moved its overall verdict to IMPROVES).

Known limits, so a reader does not credit the score with more than it does:

- It prices the coordinator and the structures around it; a decomposition elsewhere (the optimizer) reads NULL.
- A count credits a partial repair (one site fewer reads as a gain); it cannot tell a shape from its instances.
- It does not follow module-level globals into the shared-object census.
- Deleting a feature is invisible to it (above).
- Any evasion the red team did not try is open.
