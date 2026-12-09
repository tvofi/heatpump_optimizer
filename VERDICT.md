Fix review: blocked 56ffa7fb9d9d4e51d408acf1de7bdd6fe93398b8 class-open: axis d12 unenumerated (e.g. lower-zone radiators emitter row)

bus-nonce: a581a6425529938ec290a5647663f8b1

## Block

- The D12 matrix omits the emitter axis, which the setup text reaches. The body calls emitters unreached ("no text table reads them"), but `describe_setup` (topology.py:834) relabels `CONF_FLOOR_RETURN_TEMP_ENTITY` to "Radiator loop return" when the lower-zone emitter answer is `radiators`, and this diff adds that label's translation to `_FI` (topology.py:386), `_NB` (:452) and `_DA` (:519). No row in `_d12_rows` (tests/features_surface.py:2918-2927) sets `CONF_UPPER_EMITTER` or `CONF_LOWER_EMITTER`, and the file names no emitter at all. Mutant: deleting the `_FI` or the `_NB` "Radiator loop return" entry leaves `tests/features_surface.py` green (ALL 577 PASSED) and leaves `tests/features.py` green (ALL 6492 FEATURE CHECKS PASSED). So a fi/nb/da radiator install would show an English slot label, and no check would notice.
- What would clear it: a matrix row for a radiator lower-zone emitter (two-zone and single-zone, since `_zone_emitters` maps the single-zone house to the lower answer), plus the underfloor/absent null row, each asserting the slot label is translated in every shipped language. Delete one of the new entries and confirm it fails.

## Evidence

- RESULT classify: `GREEN 56ffa7fb9d9d4e51d408acf1de7bdd6fe93398b8 pending: none red: none` (merge_train.py classify --pr 4192). The only red in the packet digest, `tests / nightly-status`, is not in the owed-reds set (`tests / mutation`, `tests / typing`, `validate / validate-hacs`).
- RESULT merge-tree: `git merge-tree --write-tree origin/main 56ffa7fb` exits 0 at origin/main 8ce7daec (no conflict).
- RESULT vacuous-probe: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0`.
- RESULT kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none` (ev/kernels.log).
- RESULT head checks: features_surface.py `ALL 577 FEATURE CHECKS (surface) PASSED`; card.mjs (after plan_view.py) `ALL CARD CHECKS PASSED`; structure.py `STRUCTURE RATCHET PASSED`.
- RESULT entities.py null control: 57 FAIL lines at both merge base fadeb8cd and head. The set of check names is the same; the lines that `comm` reports as different are the planted controls `a8:register_once` and `hb:positive_control`, whose bracketed detail is randomised per run (ev/entities_fail_names_*.txt).
- Mutants killed (ev/mutants.txt): `fi` and `da` dropped from `_TRANSLATIONS` (features_surface D12 row check); a `da` card key deleted and the `da` card table renamed (card.mjs parity and registry checks); `nb` removed from `PRESET_WARNING` (entities.py "the warning is carried in code, in every shipped language"). These confirm the body's mutation proof.
- Narrative `TEMPLATES` mutants (fi `idle` deleted; nb `{kwh}` renamed `{kw}`) survive entities.py and features_surface.py; features.py:26619-26630 loops every `TEMPLATES` language for key and placeholder parity: both killed there ("every template language carries every reason key (fi)"; "every template language uses en's placeholders per key ... ['nb:manual_plan']").
- VERSION, manifest, RELEASE_NOTES.md, goldens, claim files and every `*_budgets.json` are untouched (three-dot diff against fadeb8cd is empty).
- Not re-derived: the body's per-file D6 ledger unit counts and owner_only_channel arm counts (governance figures, green in CI's instrument-self-tests).
- Round 1 of review for this PR.
