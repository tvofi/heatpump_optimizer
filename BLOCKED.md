Question: R11-D12-CAUSE-LANGUAGE-POLICY is a design-first group with no approved design; which policy for the `{error}` cause in `update_failed`, `tibber_auth_failed` and `tibber_fetch_failed` should a fixer build — keep the untranslated cause (the `tests/features.py` pin), or drop/replace it with a localised cause (the carry acc2eb62)?

Seat: fixer-r11-d12-cause-language-policy, base 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab (= origin/main at fire). No code written.

Why the fixer stops (fixer.md step 17: "a fix not sound within it stops and asks the orchestrator"; a group's architect note is followed, a departure raised, not made):

    $ git show origin/handoff/audit-r11-roster:dev/programme/rosters/wave-r11-groups.json | jq '.groups[292] | {group,kind,size,architect_note,brief,resume}'
    "kind": "feature", "size": "M", "architect_note": "",
    "brief": "Design first (new-feature-design-first): ... Choosing between the two is a decision a PR cannot take; the designer lays out both with a D12 combination matrix and a null control. ..."
    "resume": {"stage": "not-started", ... "note": "... design-first, the dispatch seat mints its designer; ..."}

    $ git ls-remote origin 'refs/heads/design/*' | grep -i -E 'cause|language'
    (no output: no design/<group> note exists)

The roster mints a designer before this fixer; none has run, so the fixer has no approved design to implement and the brief itself rules the choice out of a PR's scope.

Re-measured at the merge base (the carry still holds):

    $ jq -c '.exceptions | {update_failed, tibber_auth_failed, tibber_fetch_failed}' custom_components/heatpump_optimizer/{strings.json,translations/sv.json,translations/de.json}
    en: "Error updating data: {error}" / "...reauthenticate the integration: {error}" / "Electricity prices could not be fetched: {error}"
    sv: "Fel vid uppdatering av data: {error}" / "...autentisera integrationen igen: {error}" / "Elpriserna kunde inte hämtas: {error}"
    de: "Fehler beim Aktualisieren der Daten: {error}" / "...authentifiziere die Integration erneut: {error}" / "Die Strompreise konnten nicht abgerufen werden: {error}"

    $ grep -n "entity layer's own language" -r custom_components tests
    tests/features_surface.py:2710, tests/features.py:57249, tests/features.py:57323 ("a core step raising becomes UpdateFailed, in the entity layer's own language")

Every sv/de message still interpolates `{error}`, which the coordinator fills from `str(err)` / Tibber's reason (English), while the pin requires the cause to reach the user.

Asked of the orchestrator: dispatch this group's designer (designer.md) to lay out both options with the D12 matrix and null control, then re-dispatch the fixer against the approved note — or rule the policy here and re-dispatch.

Not pushed: refs/heads/handoff/r11-d12-cause-language-policy and the body ref — with no code, a handoff head would equal origin/main and open an empty pull request, which the brief forbids ("open no pull request").
