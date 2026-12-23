Fix review: blocked 9f36712654179a20f8358f2a483fca6d030d121d class-open: hub callback bound-wrapper object, nested def calling a helper, hub containers filled by append/item store or read by items/enumerate, payload for/with binding, override table tuple target/walrus/import/operator.setitem, tuple-placed dynamic boundary import, private-global tuple target/walrus/self-rebind

bus-nonce: 03ae0c291d0d9e65dc027ee31a4d6dec
pending-ci: gate

Round 1. Every spelling the finder planted is closed at this head. The sets the issues state are not: the body names no enumeration rule and dispositions no seam (fix-review.md step 6, fixer.md step 8), and the seams below still read 0.

## Block

**1. Open seams.** "Real tree" means planted on a copy of the package with the finder's `m7lib.py` and read by `vector.measure`; its control moved at the same anchor. "Fixture" means the PR's own synthetic package in `tests/arch_score.py`. The rest of each list was driven on the fixture only.

- **#4678, D7-k1-16** (the issue's seam list says "lambda, a nested def closure, a bound wrapper object"). `_M7Wrap(self._on_defrost_event)` as the callback: `hub_solve_writes` 0, control 1 (real tree). `event_roots` skips any argument of a package-class call (`hub_solve_writes.py`, `callee[0] in ("func", "class") and (target is None ...)`). This seam is named in the issue and mentioned nowhere in the body.
- **#4678, D7-k1-13** ("nested defs, lambdas"). `def _i(cfg): _m7_bump(cfg)` then `_i(<hub>)`: 0, control 1 (real tree). `_bind_nested` fills `nested_penv`, but only `writes` reads it; `_propagate` still evaluates the nested body's calls in the enclosing environment, so the hub stops one call deep. Fixture only: `f = _bump; f(<hub>)` and `(lambda cfg: _bump(cfg))(<hub>)` read 0.
- **#4678, D7-k1-14** ("every container a hub is placed in"). `hubs.append(<hub>)` then a loop, `d["c"] = <hub>` then `d["c"].f = ..`, `for _k, cfg in d.items()`, `for _i, cfg in enumerate([<hub>])`: all 0 (real tree; the control is D7-k1-13's direct call, 1, planted at the same anchor in a separate run). Fixture only: `dict(c=<hub>)`, `list((<hub>,))`, `cfg, n = t` from a tuple variable, `d.pop("c")` read 0.
- **#4678, D7-k1-15** ("every generator / context-manager function whose yield carries a hub"). `cfg = next(self._sub_gen())` reads 0 (fixture).
- **#4679, D7-k1-18** ("every binding form var_keys has no arm for"). `for extra in (_m7_view(),): data = {**data, **extra}`: `untyped_payload_keys` 0, control 1 (real tree). On the fixture a `for` target and a `with ... as` target give value 0 and an empty `dynamic_key_sites`, so these do not fail closed either. `operator.setitem(data, "p", 1)` likewise.
- **#4680, D7-k1-21** ("every non-display spelling of the table"; the issue asks to refuse a spelling it cannot read "rather than return {}"). `ENTITY_FAMILY_OVERRIDES, _M7 = {...}, 1` and `operator.setitem(ENTITY_FAMILY_OVERRIDES, ...)`: `family_orphan_overrides` 0, literal control 2 (real tree). On the fixture `overrides()` returns `{}` without raising for the tuple target, a walrus, `from .other import ENTITY_FAMILY_OVERRIDES`, `operator.setitem`, and a table bound from a name mutated before or after the binding. The body's "raises `ValueError` on unreadable or mutated override tables" is false for these.
- **#4681, D7-k1-22** ("every route by which graph() adds a boundary root to ext that unused_boundary_imports does not enumerate"). `_a, _b = importlib.import_module("homeassistant"), 1` with neither read, and `(importlib.import_module("homeassistant"),)` discarded: `unused_boundary_imports` 0, control 1 (real tree). `importlib.import_module("homeassistant").const` as a bare statement reads 0 (fixture). The predicate looks at the call's direct parent only.
- **#4675, D7-k1-10** ("every binding form a keep-alive can take that C7's two predicates do not reach"). `_KEEP_ALIVE, _KEEP_B = (lambda o: ..), 1`, `(_KEEP_ALIVE := (lambda o: ..))`, and `_KEEP_ALIVE = _KEEP_ALIVE + [lambda o: ..]`: `unread_private_globals` 0, control 1 (real tree). Fixture only: a `for` target, `a = _K.append; a(..)`, `heapq.heappush(_K, ..)`, and a bare `_K` statement.

To clear: name per issue a rule that enumerates its set, run it, and list each returned seam in `## Figures` as closed, already guarded, or a residue category the body states. A structural close is available for several: treat every binding form through one target walker, and raise or record a site when the walker meets a form it does not know.

**2. New arms no test holds.** Each is one edit to an arm this diff adds, under `tests/arch_score.py --stored`; the inert edit (`NULL`) stays green. These survive, and are owed with the re-cut:

- `common_get_values` (the `.get` arm in `_call_roles`)
- `common_cm_return` (`common.py:640`) and `common_role_class_inst` (`common.py:610`): both already admitted as survivors in the body
- `common_shadow` (a nested def's parameter shadowing an outer hub)
- `layering_annassign_dyn`, `layering_walrus_dyn`
- `payload_fromkeys`, `payload_boolop`
- `family_double_assign`, `family_nested_assign`, `family_augassign`, `family_mutator_call` (four of the refusals the body claims; only the subscript refusal and the unsupported call are tested)
- `c7_operator_setitem`

## Findings

- `dynamic_key_sites` is written into the metric's details and read by no gate: a tree-wide search finds only the writer and the new test. A `{k: v for k, v in d.items()}` view on the real tree therefore leaves `untyped_payload_keys` at 0 with no gate-visible signal. The issue allowed a dynamic site as the closing form, so this is not part of the block. Carry: dismissed: the issue's own suggested fix accepts a dynamic site

## Notes

Note: figures: the body quotes 197 checks; this head runs 199. It quotes 70 of 181 failing at the base; the head's test file on merge base `c2f41ca8` fails 75 of 199. Both moved with the main merge.
Note: docs: `tools/audit/archscore/ABOUT.md` still describes C7, C15, C16 and C19 as before this diff.

## Evidence

- RESULT finder harnesses, merge base `c2f41ca8` against this head: 11 with a HOLE verdict line read HOLE at the base and NO-HOLE at the head. `a2_keepalive_respelled.py` reads `unread_private_globals` 0 and 0 on its two holes at the base, 1 and 1 at the head. `m7_hub_seen_spellings.py` ran rc 0 at both ends.
- RESULT `arch_score.py --stored` 199 of 199; `arch_score_head.py` 18 of 18; `structure.py` passed; `score.py --diff` from the merge base dS +0.0000 NULL.
- RESULT vectors: the only metric that differs between the ends is `shared_inplace_writes`, 1 to 3, as the body states; the budget on main is already 3.
- RESULT mutants: 10 killed, 13 survived, inert edit green. All five spec-named PROOF arms in the body (card private member, card span exclusion, layering dynamic expression, annotation only, yield) are killed by this driver. The five LINE_REVERT proofs were not re-run.
- `VERSION`, `RELEASE_NOTES.md`, `custom_components/`, golden files and `tests/closures.json` are untouched, so no claim is owed and no kernel run applies.
- The head merges cleanly with origin/main (`git merge-tree` rc 0).
- CI: classify prints `RED ... red: gate`. Two gate runs failed on "run(s) [51236729696] at this head are still being judged"; the later two were cancelled at 08:49Z. By the orchestrator's rule this is not a block. No other check run failed; the other two cancelled runs are `sweep-self`.
- Instruments: `rv_open_seams.py`, `reviewer_probe.py` and `reviewer_mut.py` are reviewer-built; the first uses the finder's library and plant anchors. The probe's `C7` rows for a dunder name, a public class attribute, a function attribute and a post-class `setattr` are outside the issue's set and are not claimed. Its boundary rows for `assert` and `if` fall under the bare-read residue ABOUT.md already states, and are not claimed.
