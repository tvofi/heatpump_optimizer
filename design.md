# Design: R11-SEAM-docs (round 11, size L)

Architect note, extended (`dev/governance/roles/designer.md`). Plan: ADR-010 on
`plan/r11` (`dev/audit/rounds/round11/PLAN/`). Base `origin/main`
2d6151ee6755c3b477828f2bac966286e4f02a7f; no predecessor handoff head is read:
twelve `after` groups are merged into it, `R11-SEAM-product-text` and
`R11-SEAM-combi-split` are not. Harnesses are `dev/audit/rounds/round11/D5/s2/`
and `D6/s1/`, `D6/s7/`, run here with `PYTHONPATH=tests/hastub`. No production
code on this ref.

## 1. Each finding at the base

| finding | harness, RESULT at base | live |
|---|---|---|
| D5-s2-01 | `structure.py`: dup_paragraph 15, menu_twin_drift 15 of 25, dup_fence 4 | yes |
| D5-s2-02 | `structure.py`: orphan_doc 2 (`docs/CONTRIBUTING.md`, `docs/ecl110.md`) | yes |
| D5-s2-03 | `basis.py`: basis_gap_pct 18.9, basis_stated 0 | yes |
| D5-s2-04/05/06 | `comments.py`: false_units 2, long_sentences 8 (5, 2, 1) | yes |
| D5-s2-08 (+D6-s1-01) | `defaults.py`: BAD how-it-works.md:1045 indoor and tank 60 vs 360; harness then stops on a removed pump_arbiter name. Legionella (const 7.0, docs 7) and echo grace (doc 20 s, const 20) agree; `defaults_table.py` mismatches 0 | input age only |
| D5-s2-09 | `cycling.py` stops on a moved field; text unchanged at how-it-works.md:859 "smooth term", :875 "prices swings" | yes |
| D5-s2-10 | `dhw_enable.py` stops: resolver now public, thermal_model.dhw_enabled_from_config, same branch order; text at how-it-works.md:309 | yes |
| D5-s2-11 | `menu_order.py`: quick_setup_from_end 2, last_entry advanced; text setup.md:140 | yes |
| D6-s1-02 | `claims.py` (stale anchors tolerated in a scratch copy): legionella_default true (7); learner_converges_35pct **true**, scale 1.000->1.331, breach 10.39->0.26 K·h | **no** |
| D6-s7-01 | `contributing.py`: ci_skipped 8+5+8 = 21 before a new API path stops it; text CONTRIBUTING.md:55 and :21 | yes |
| Carry 1 | config_flow.py:2436 and modbus_prefill.py "two_zone_enabled": the pre-fill suggests a flow target only under water control **and** two-zone, the row configuration.md:156 says exactly that | **no (null)** |
| Carry 2 | heat-curve.md:330 "third party"; control 27.12 at T=8.25 vs 27.59 at 6.5 recomputed here | yes |

D6-s1-02 and carry 1 are verify-only: the fixer re-runs them at its base and
records the null; neither sentence changes unless the re-run is FALSE.

## 2. Owning seam

`reader docs`: `README.md` and `docs/*.md`, the generators under `docs/img/`,
pinned by `tests/doc_claims.py`. `tests/seam_map.json` maps no doc. Production
is read, never edited: a sentence that disagrees with code is corrected to the
code. No concern needs two owners.

## 3. Shape

**A. One home per fact (D5-s2-01).**
- Options-page table: home `docs/configuration.md` "Changing settings later".
  README "Changing settings after setup" keeps its count sentence (README is
  the one document `check_prose_tree_counts` reads for the editable-page shape)
  and a link; its table goes. Each of the 15 drifted rows is verified against
  the page before the cut; the surviving row carries the true union (silent
  mode on Fuse and peak guards, the controller time constant, "price source").
- configuration.md's seven wizard/options pairs: the options-page row is the
  home (the arms "a field the docs place on an options page is on that page"
  and "every user-facing surface has its home" read it); the wizard row
  becomes a pointer.
- Setup-flow diagram: home README Quick start (its PNG twin and
  `check_quickstart_numbering` read it there); configuration.md and setup.md
  link to it. The R9-WEB-4 arm "the three setup-flow diagrams are identical"
  becomes "exactly one setup-flow diagram in the corpus, in README.md".
- Interval sequence diagram: home how-it-works.md; README's facts absent there
  (legionella clock, fuse caps) move into it, README links. Its render
  `docs/img/readme/mermaid-one-interval*.png` and its `mermaid_figures.json`
  row go with it; the README-graphics arm's null control at
  tests/doc_claims.py:4422 "mermaid-one-interval-dark.png" plants on that
  figure and is re-pointed at the setup-flow figure, or it reads vacuous.

**B. Numbers and mechanisms the code holds.** how-it-works.md:1045: 360 min
for indoor, tank, floor-return and lower-floor probes (report-on-change
probes), 60 for valve outlet and wood tank, from `const.INPUT_MAX_AGE_MINUTES`.
:859 and :875 to the per-start term and the commit pass, pointing at "A priced
start is counted as one start". :309: planned when "The house has a hot water
tank" is ticked; an entry without the switch infers it from sensor, volume or
windows. setup.md:140: last of the eight pages, above Advanced settings.
how-it-works.md "Active system identification" and the README Learning Model
Status row: the identification loss is on the configured zone total and reads
below `heat_loss_w_per_k` once the learned lower-floor ratio leaves 1.

**C. Reachability (D5-s2-02).** One link from `docs/architecture.md`'s
opening paragraph to CONTRIBUTING.md. `docs/ecl110.md` is out of scope: it is
the moved-page stub `MOVED_PAGES` keeps resolvable.

**D. CONTRIBUTING.md (D6-s7-01)** to `tools/ci/prelude.py`,
`tools/pr/outside.py` and `checkPrBody`: a fork run is scoped like any pull
request; the table admits the PR's own delivery row, puts CODEOWNERS-owned
`dev/audit/` paths in owner-read and `tests/README.md` in refused; `## Head`
names the head commit.

**E. Generators (D5-s2-04/05/06).** make_model_figures.py's docstring: in
`tests/doc_claims.py`'s closure, an edit selects it. make_card_figures.mjs's
FONT comment: the system stack shared with make_model_figures.py. Split the
eight long sentences.

**F. Carries.** Carry 2: the mark becomes the measurement (one install,
firmware 3.92.3, five E/F points within 0.1 K), T is the instantaneous outdoor
temperature; the new mark joins the legend at heat-curve.md:299. Carry 0:
after the card and product-text merges, `tests/plan_view.py` then
`HPO_PAGES_OUT=docs/img/card node tests/card_browser.mjs`; P40 checks size and
structure, so the PR body records the base `cmp` and the recording host.

**G. Barrier (I5 is `barriered`; any instance owes it).** Two arms in
`tests/doc_claims.py`, each with anchor and null control: (1) mechanism-prose
numbers against production, `defaults.py`'s 57 pairs ported (anchor: pair
count; null: the 360 planted back to 60 is FALSE); (2) one home: dup_paragraph
and dup_fence zero over README and docs/*.md, orphan_doc zero less
`MOVED_PAGES` stubs (null: a planted repeat and an unlinked doc each red).

## 4. Alternatives

- Keep three pinned setup-flow copies: drift is already blocked, but every
  edit lands three times and dup_fence stays 3.
- Home the interval diagram in README: its version lacks the hot-water-first
  LP and co-optimization steps how-it-works.md carries.
- CONTRIBUTING.md as a README Documentation row: `build_docs.mjs` renders every
  row (EXCLUDE is empty), so a contributor page joins the product site or a
  third file outside the seam changes.

## 5. Sibling sites

`structure.py` dup_paragraph/dup_fence/menu_twin_drift/orphan_doc lines;
`defaults.py` BAD lines and `defaults_table.py`; `grep -n -i 'step-to-step\|prices swings\|smooth term\|activates as soon as\|last entry\|nothing is skipped' README.md docs/*.md`
(5 lines at base, all above); `comments.py` false/long lines. D12 cells: none;
no behaviour changes.

## 6. Evidence

Text-only, so no failing production test: the failing test is the two new
arms, red at the base and green at head. Each stale harness (`defaults.py`,
`cycling.py`, `dhw_enable.py`, `contributing.py`, `claims.py`) is ported to the
moved names and run at base and head. Mutation targets: the comparison lines of
both new arms and the rewritten R9-WEB-4 predicate. Goldens: none; claim files
byte-identical.

## 7. Order and carries

Last group: starts from main once `R11-SEAM-product-text` and
`R11-SEAM-combi-split` (README.md, tests/doc_claims.py) merge, then re-measures
§1. Files beyond the roster's: `docs/architecture.md`,
`docs/img/readme/`, `tests/doc_claims.py`. Owes carries 0, 1, 2; receives none
else. No p1/p2 split: no pinned grader registers anything here.
