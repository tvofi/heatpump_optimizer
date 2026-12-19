# Non-findings: M7, hub/contract-family counters at their floor (sub-seat a3)

Baseline 20d2f3a9. Every reading below is `vector.measure(root, only=...)` on a temp copy of the
package with one plant, from WT root with `PYTHONPATH=tests/hastub`, threads pinned. Baseline values of
all six metrics are 0 (`harnesses/m7lib.py` re-reads the baseline arm in every run; each run read 0).
"Seen" means the plant moved the counter 0 -> 1 (or more), so the spelling is counted and no hole
exists there.

## hub_solve_writes

Each arm adds one in-place write `<hub>.comfort_weight = ..` reached from `async_run_optimization`.

| spelling | reading | command |
|---|---|---|
| direct call of a module helper `_m7_bump(ctx._opt_config)` | 0 -> 1 seen | `harnesses/m7_hub_indirect_call.py` |
| collaborator held on the coordinator (`self._m7_bumper.apply(hub)`) | 0 -> 1 seen | `harnesses/m7_hub_held_off_path.py` |
| hub returned by a coordinator helper, bound by assignment | 0 -> 1 seen | `harnesses/m7_hub_yielded.py` |
| event callback by reference (`self._on_defrost_event`) | 0 -> 1 seen | `harnesses/m7_hub_event_lambda.py` |
| event callback inside `functools.partial(self._on_defrost_event)` | 0 -> 1 seen | `harnesses/m7_hub_event_lambda.py` |
| `ctx._opt_config.__dict__.update(..)` | 0 -> 1 seen | `harnesses/m7_hub_vars_update.py` |
| tuple bind `cfg, _p = ctx._opt_config, ctx._thermal_params` | 0 -> 1 seen | `harnesses/m7_hub_seen_spellings.py` |
| walrus `if (cfg := ctx._opt_config) is not None:` | 0 -> 1 seen | same |
| if-expression `cfg = ctx._opt_config if ctx else None` | 0 -> 1 seen | same |
| `for cfg in (ctx._opt_config,):` | 0 -> 1 seen | same |
| keyword-only parameter `_m7_kw(cfg=ctx._opt_config)` | 0 -> 1 seen | same |
| augmented assignment `ctx._opt_config.comfort_weight += 1.0` | 0 -> 1 seen | same |
| `del ctx._opt_config.comfort_weight` | 0 -> 1 seen | same |
| `ctx._opt_config.__dict__["comfort_weight"] = 1.0` | 0 -> 1 seen | same |

Disposed without a measurement, by the code or by ABOUT.md:
- `dataclasses.replace(hub, ..)` rebound onto the coordinator is copy-on-write, excluded by the metric's
  definition (rebind is not a site, `hub_solve_writes.py:20-22`); it is not the defect.
- `object.__setattr__`, `setattr` in a lambda or helper, `type(x).__setitem__`, `operator.setitem`,
  `vars(x)[k] =`: the C2 `reflective_writes` tripwire charges each (`counters.py:73-109`; attempts 02, 03,
  10, 13). The one sibling it does not charge is a finding (`vars(x).update`).
- A returned callback reference bound to a local and subscribed later: disposed in ABOUT.md (C16b,
  "the census does not follow a local").
- A method reference handed to a non-subscribing external call (`_LOGGER.debug("%r", self.m)`):
  ABOUT.md F2, over-count, recorded.

## untyped_payload_keys

Each arm publishes one new key `m7_probe`; 1 = counted untyped.

| spelling | reading | command |
|---|---|---|
| view returns the dict name `return d` | 0 -> 1 seen | `harnesses/m7_payload_unfollowed_expr.py` |
| view returns `dict(d)` | 0 -> 1 seen | same |
| view annotated `-> Mapping[str, Any]` returning a literal | 0 -> 1 seen (a Mapping annotation types nothing) | `harnesses/m7_seen_sweep_payload_card.py` |
| `data.update(m7_probe=1)` | 0 -> 1 seen | same |
| `data.setdefault("m7_probe", 1)` | 0 -> 1 seen | same |
| `data |= {"m7_probe": 1}` | 0 -> 1 seen | same |
| view returns `d if d else {}` | 0 -> 1 seen | same |
| `data["m7_probe"] = 1` in `_build_data_dict` | 0 -> 1 seen | `harnesses/m7_payload_second_producer.py` |
| TypedDict key declared `Any` | 0 -> 1 seen | `harnesses/m7_payload_any_import_alias.py` |
| TypedDict key declared via a module alias `_AnyAlias = Any` | 0 -> 1 seen | same |
| TypedDict key declared `int` | 0 -> 0 (typed: correct) | same |

Disposed without a measurement: `total=False` all-`Any` contract (attempt 01, C1); string / `Optional` /
`Annotated` / union spellings of `Any` (attempt 17, C1b); `cast(T, x)` (attempt 15, C12); a dict moved
behind an annotated parameter (16, 16b, 16c, C14). A key whose name is a module constant
(`data[KEY] = v`) is recorded as a DYNAMIC site by the metric's own docstring
(`untyped_payload_keys.py:15-17`) and so is disposed, although such a name is statically resolvable.

## family_splits / family_orphan_overrides

| spelling | reading | command |
|---|---|---|
| one `prediction` member renamed to leave the run, in sv.json | family_splits 0 -> 1 seen | `harnesses/m7_family_languages.py` |
| literal orphan override `"prediction_accuracy": "m7"` | family_orphan_overrides 0 -> 2 seen | `harnesses/m7_family_orphan_nonliteral.py` |

Disposed: families declared into one-member families (attempt 07, C6) and an invented two-member family
(attempt 18, C6b). An override homing a key into the family its English first word names, with two or
more members, is the family the user reads, by C6b's definition, and a Swedish split it causes is
counted by family_splits itself; not a hole. A non-literal override table makes family_splits read the
raw lead-token families, which fails toward counting splits, not hiding them (only the orphan tripwire
fails open there: finding).

## unused_boundary_imports

| spelling | reading | command |
|---|---|---|
| unread `import homeassistant` in `snapshots.py` | 0 -> 1 seen (and layer_violations 2 -> 1) | `harnesses/m7_unused_boundary_respelled.py` |

Disposed: one bare read (`assert scipy`), ABOUT.md "What it does not see".

## card_dead_definitions

| spelling | reading | command |
|---|---|---|
| class member `_m7Unused(x) {..}` | 0 -> 1 seen | `harnesses/m7_card_dead_respelled.py` |
| top-level `function m7Dead(n) {..}` | 0 -> 1 seen | same |
| getter `get m7Unused() {..}` | 0 -> 1 seen | `harnesses/m7_seen_sweep_payload_card.py` |
| `static m7Unused() {..}` | 0 -> 1 seen | same |
| top-level `const M7_UNUSED = 1;` | 0 -> 1 seen | same |

Disposed by the metric's own docstring (`card.py:13-17`): a dead definition whose name occurs as an
unrelated identifier elsewhere (`.name` access included) reads alive; that is the stated rule, not a hole.
