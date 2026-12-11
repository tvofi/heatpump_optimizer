Fix review: blocked 2e068d4f103b67825aac8e2896bdbf0c0e917f5e class-open: axis shipped-language unenumerated (e.g. da.json:comfort_band_contradiction)

bus-nonce: b1aa63d966272376b6bff81643db0607

## Block

- class-open: axis shipped-language unenumerated (e.g. da.json:comfort_band_contradiction). The body claims that each known failure class renders its own sentence "in every shipped language (en, sv, de, da, fi, nb)". Barrier arm 2, `_sp_bare_templates` in `tests/features_surface.py` (line 3220 at head), still reads `n in ("sv.json", "de.json")` only. The check's name is "no sv or de template is only placeholders, prose spliced whole into it (#3798)". The delta commit 1fac69424 added da, nb and fi to `_SP_MARK` and `_CL_MARK`, but it did not add them to arm 2's language set. As a result da, fi and nb are shipped translated languages that no rule reads for a whole-prose splice.
  - Perturbation (ev/m_da_surface.log): at head, set `translations/da.json` `issues.comfort_band_contradiction.description` to `"{problem}"`. `{problem}` carries English prose, and the placeholder set still matches `strings.json`. Result: `tests/features_surface.py` prints `ALL 646 FEATURE CHECKS (surface) PASSED` (rc 0). `tests/features_plan.py` also passes 210/210 (ev/m_da_plan.log). `tests/entities.py` has no translation, placeholder or da.json FAIL line; its 58 FAIL lines are all no-`.git`/environment lines of an archive copy (ev/m_da_entities.log). `tests/features.py` on the mutant gives `1 of 6489 FEATURE CHECKS FAILED`, and that one is "the path that proceeds still stamps a resolvable recorded_at (#363)" `[recorded_at = 'unknown']`, which is the archive copy having no `.git` (ev/m_da_features.log).
  - Null control (ev/m_sv_surface.log): the same edit in `sv.json` gives rc 1, `FAIL no sv or de template is only placeholders ... [['sv.json:comfort_band_contradiction']]`.
  - Repair: arm 2 should read every translated catalogue, for example every `translations/*.json` except `en.json`, rather than a literal pair. Its check name and the body's arm 2 description should follow. The in-run null control needs to stay green. Today no da, fi or nb template is bare: a scan of all six catalogues with `_SP_ONLY_SLOTS` returns empty, so the widened rule should pass at this head.

## Findings

- Follow-up: carried unchanged from the earlier verdicts. The base `comfort_band_contradiction` issue texts (`{problem}`) have no producer left. They are kept for issues persisted before the upgrade. Carry: dismissed: unreachable text, no user sees it after the first cycle; removal is a cleanup, not a defect.
- Note: body-stale: the `## Forward-carry` item on `supply_hold.py` `{mode}` names "the sv and de text of `pump_mode_cooling` and `pump_mode_cooling_kept`". Since main shipped them, da, fi and nb also render that English label. The destination group should enumerate every translated catalogue. Carry: R11-SEAM-REASON-TEXT-SPLICE

## Evidence

- Round 3: a delta round over the reviewed head 59319d80f6c2b058768e0797a8f10dddb01f702e.
  - Head measured: 2e068d4f103b67825aac8e2896bdbf0c0e917f5e. It equals the PR head read via REST (`pulls/4222` `.head.sha`).
  - Merge base fdb191b008 = origin/main. `git merge-tree --write-tree origin/main <head>` exits 0 (tree 9f46427663).
  - Roles are current: the three-dot diff over `dev/governance/roles/` is empty.
- `review_carry.py 59319d80 2e068d4f` prints FRESH-REVIEW. Its branch-only commits are:
  - acca0c4c2, 1c0adaa8a and 2e068d4f1, three merges. For each, `git merge-tree --write-tree <parents>` equals the commit's tree, so each is an automatic merge with no hand resolution.
  - 869cad1b5: da/fi/nb translations.
  - 1fac69424: `_CL_MARK` and `_SP_MARK` gain da, nb and fi.
- Production delta: the three-dot production diff at the head, excluding `translations/{da,fi,nb}.json`, has +/- lines identical to the same diff at 59319d80 (ev/prod_delta.diff is empty). So the only production delta is the three catalogues. The widening is limited to them, with the risk that a translated message drops or mis-names a placeholder the code formats.
  - Catalogue parity (my script ev/cmp.py, builder: this reviewer): flatten `strings.json` and each translation to dotted keys, then compare missing keys, extra keys and the `{name}` set. Every file gives missing 0, extra 0, placeholder-mismatch 0 (ev/parity.txt). This re-derives the body's "0 lines across all seven files".
  - The new and changed issue keys in da/fi/nb are translated prose, not English. The mark in each is da "teknisk detalje", nb "teknisk detalj", fi "tekninen tieto", matching `_SP_MARK`/`_CL_MARK`.
- Tests at head (`git archive` copy, `PYTHONPATH=tests/hastub`):
  - `tests/features_surface.py`: `ALL 646 FEATURE CHECKS (surface) PASSED`.
  - `tests/features_plan.py`: `ALL 210 FEATURE CHECKS (PLAN SEAM) PASSED`.
- Mutation proof of the delta: the body records that reverting 1fac69424 stops both scripts with `KeyError: 'da.json'`. The barrier arms that iterate `_SP_DOCS` (arm 1's mark derivation) do read da/fi/nb. Arm 2 is the exception, quantified above.
- Round-note `vacuous_probe.py` at head: `VACUOUS-PROBE: PASS -- 9 changed production file(s); rule A 0, B 0, C 0 (25 line revert(s), 0 hand-owed)` (ev/vacuous_probe.out).
- Steps 4/5: no golden, claim file, VERSION, manifest or notes heading moves in the delta.
- CI (REST check-runs at head, ev/checks.txt):
  - `gate` is completed/failure, but `merge_train.py classify 2e068d4f --pr 4222` prints `WAIT 2e068d4f103b67825aac8e2896bdbf0c0e917f5e pending: gate red: none` (rc 3; ev/classify.log).
  - `tests / nightly-status` failure is outside the owed-reds set (ev/owed_reds.txt), so it is not owed an answer.
  - Several required lanes were still in progress. This block is on test code, so it does not wait on them.
- Previous verdict's findings: the follow-up is carried above. The stale-line note is resolved: the probe now prints rule C 0.
- seat_comms heartbeat ran (topic rev-4222).
