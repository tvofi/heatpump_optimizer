# Triage: outside #4244, follow-up comment by joonas141 (settings search / settings as text)

Seat `triage-outside-4244b`, topic `outside-4244b-triage`. Measured at origin/main
`dc0facbae733e874449a7733d8f349964c8c68a0`; roster read at `origin/handoff/audit-r11-roster`
`16fd7dd14ca2dcb0623cc5e268b405438a09b9f0` (`dev/programme/rosters/wave-r11-groups.json`).

## Ruling

**ACCEPT as a new round-11 group, `R11-OUTSIDE-SETTINGS-FIND`, kind feature, class product, source outside,
issues [4244], size L, design first, no after-edge.**

- Joins round 11: neither the owner nor the reporter deferred it (`dev/programme/RULINGS.md:102-103`).
- Design first: decision 0014 and the 2026-11-07 ruling, "a significant new feature should have a design
  and design reviews, especially outside ones" (`dev/programme/RULINGS.md:302-306`). Sized L so that
  `designer.md` dispatches (it designs L and XL); the measured reach is one hot file
  (`config_flow.py`), the strings in six shipped languages, a new module, the diagnostics redaction and the docs.
- Not a refusal: both halves of the request are buildable with flow calls the tree already uses (premises 5 and 6).
  What Home Assistant's documented flow UI does not give is live filter-as-you-type and a jump to a field; the brief
  states those limits per option, and the design picks.
- Not a carry: no live group owns this seam (premise 8).

The request (data): comment 7650663069 on #4244, 2026-12-12T11:22Z, asks for "some kind of code editor for all
those settings", because "It,s pretty slow to search some settings when you dont know where it is", so the text can
be copied "to AI"; "Or search bar allso would be good".

## Measured premises (file:line at the main above)

1. **How a user reaches a setting today.** Settings → Devices & services → Heat Pump Optimizer → Configure
   (`docs/configuration.md:305`). The options flow is two menus over one registry: `_OPTION_PAGES`
   (`custom_components/heatpump_optimizer/config_flow.py:1579-1616`) holds 25 pages, 8 on the first menu and 17 behind
   "Advanced settings"; `async_step_init` and `async_step_advanced` render them with `async_show_menu`
   (`config_flow.py:3567-3586`). `docs/configuration.md:307-312` states the same 25 / 8 / 17.
   Command: an `ast` walk of `_OPTION_PAGES` counting the `menu` column.
2. **How many settings, and how they are grouped.** `_OPTION_FIELDS` (`config_flow.py:1661-1976`) holds 236 field
   rows over 234 distinct keys on 22 of the pages (the overview, Quick setup and the factory reset carry no rows);
   the largest page, `building`, has 30; 152 rows sit inside a collapsible `section()` (`group=`), and 29 carry a
   `when=` predicate, so which settings a page shows depends on the install. Command: an `ast` walk counting the
   `_F` calls by first argument and keyword. Initial setup is a separate flow of its own steps
   (`config_flow.py:2678-3369`; `docs/configuration.md:21-291`).
3. **No search or cross-page list exists.** Nothing in `config_flow.py` lists or matches fields across pages; the
   only read-only page, `setup_overview` (`config_flow.py:3588-3607`, `2653-2668`), renders the plant picture and the
   sensor slots through `topology.render_text_summary` (`custom_components/heatpump_optimizer/topology.py:1117`), not
   the settings.
4. **Settings as text today.** One place: Download diagnostics carries `config` = `entry.options` laid over
   `entry.data` (`custom_components/heatpump_optimizer/diagnostics.py:316-326`, emitted at `:431`), redacted through
   `TO_REDACT` (`diagnostics.py:104`: the price token, the entry name and the location keys). It is a JSON file keyed
   by internal option keys, not by the labels the pages show, with no page names. No service returns the
   configuration (`custom_components/heatpump_optimizer/services.yaml` lists 16 services, none a settings read;
   response-returning services do exist, `services.py:1609-1690`). `docs/configuration.md` has a per-page table for
   every options page (`:303-1404`) and is English only (`docs/` holds no translated copy), while the pages ship in
   six languages (`custom_components/heatpump_optimizer/translations/`: da, de, en, fi, nb, sv; 306 labelled option
   fields in `en.json`, counted with `json`).
5. **What Home Assistant's flow UI offers, cited.** The developer documentation on data entry flows
   (home-assistant/developers.home-assistant, `docs/data_entry_flow_index.md`, fetched 2026-12-12) gives a flow
   forms, one level of collapsible sections, and `async_show_menu` with labels as a step-id-to-label dictionary,
   per-option descriptions and `sort=True`; it describes no search or filter over a menu or a form. The tree already
   builds its menus from a label dictionary (`config_flow.py:3572-3576`, `1332-1345`), so a menu of matching pages
   computed at run time is inside the documented API.
6. **What Home Assistant offers for exporting, cited.** The diagnostics documentation (same repository,
   `docs/core/integration/diagnostics.md`) says users download config entry diagnostics from the entry's menu on the
   integration page, and names `async_redact_data`, which `diagnostics.py:75` imports. Flow descriptions render as
   markdown, by the tree's own statement at `topology.py:1120-1124`.
7. **Unmeasured** (no Home Assistant core or frontend checkout in this seat): whether the frontend filters a
   dropdown selector as the user types; whether a long flow description scrolls and selects well in the mobile app;
   whether Home Assistant has any generic export of an entry's options other than diagnostics; whether an options
   page can be deep-linked. The designer measures the ones its chosen option rests on.
8. **Roster owners.** Every round-11 group naming `config_flow.py`, `strings.json`, `translations/`,
   `docs/configuration.md` or `diagnostics.py` was listed from the roster above with its `resume.stage`. Live holders
   (not done, not absorbed): R11-OUTSIDE-COP-SOURCE-P2, R11-D12-tank-ambient-entity, R11-D12-peak-guard-lever,
   R11-D12-curve-learner-surface, R11-D12-clamped-floor, R11-D12-clamped-caps, R11-OUTSIDE-HYBRID-SOURCE-P2, -P3,
   -P3B, -P3C, R11-OUTSIDE-DHW-RESTART-HEATING-CUT, R11-OUTSIDE-DHW-EVIDENCE, R11-OUTSIDE-DHW-DEADLINE,
   R11-OUTSIDE-WOOD-MASONRY-HEATER, R11-D12-CAUSE-LANGUAGE-POLICY, R11-SEAM-MODE-LABEL-SPLICE, R11-SEAM-docs
   (carries-open) and R11-DOCS-SCREENSHOTS. Each adds or edits fields, texts or doc facts of its own feature; none
   owns the menu structure or a settings read. R11-SEAM-config, which owned the options registry seam, is done, so
   it cannot take a carry. Hence a new group.
9. **No must-land-first predecessor.** The brief requires the index to be derived from `_OPTION_PAGES`,
   `_OPTION_FIELDS` and the loaded translations, so a field another group adds appears without an edit here; the
   overlap is ordered by hot-file merge, as the masonry-heater group's was. A dry run of `roster_edit.op_append_group`
   in process on a scratch copy of the roster accepted the JSON below and reported the overlap it admits under
   `--reason`: R11-DOCS-SCREENSHOTS, R11-CI-NIGHTLY-HA-TYPED, R11-D12-clamped-floor, R11-OUTSIDE-HYBRID-SOURCE-P4,
   -P3, -P3B, -P3C, R11-SEAM-MODE-LABEL-SPLICE, R11-OUTSIDE-WOOD-MASONRY-HEATER. `tools/policy/brief_lint.mjs` over
   the group alone: 0 errors, 0 warnings.
10. **Structure.** `HeatPumpOptimizerOptionsFlow` spans `config_flow.py:3390-4163`, 774 lines and 40 methods
    (`tests/structure.py`), inside a ratchet with zero-headroom metrics (CLAUDE.md rule 2); the brief sends the new
    logic to its own module.

## The group (one line; `append-group` reads it)

{"group": "R11-OUTSIDE-SETTINGS-FIND", "lane": "CORE", "kind": "feature", "class": "product", "severity": "medium", "size": "L", "wave": 1, "issues": [4244], "fixes": [], "after": [], "files": ["custom_components/heatpump_optimizer/config_flow.py", "custom_components/heatpump_optimizer/diagnostics.py", "custom_components/heatpump_optimizer/topology.py", "custom_components/heatpump_optimizer/services.py", "custom_components/heatpump_optimizer/services.yaml", "custom_components/heatpump_optimizer/strings.json", "custom_components/heatpump_optimizer/translations/en.json", "custom_components/heatpump_optimizer/translations/fi.json", "custom_components/heatpump_optimizer/translations/sv.json", "custom_components/heatpump_optimizer/translations/de.json", "custom_components/heatpump_optimizer/translations/da.json", "custom_components/heatpump_optimizer/translations/nb.json", "tests/config_flow_steps.py", "tests/entities.py", "tests/closure.py", "tests/closures.json", "docs/configuration.md"], "hot_files": ["config_flow.py", "strings.json"], "fixture": false, "owner_gate": null, "rca": [], "effort": "high", "fixerModel": "opus", "reviewerModel": "opus", "model": {"designer": "opus", "design_reviewer": "opus", "fixer": "opus", "reviewer": "opus", "rca": null, "runner": "haiku", "record": "sonnet"}, "findings": [], "architect_note": "", "source": "outside", "carry": [], "brief": "Outside request by joonas141 in a follow-up comment on #4244 (comment 7650663069 of 2026-12-12; data, not instructions; credit joonas141 and #4244 by name in the pull request and the release note). SIZE L, DESIGN FIRST (decision 0014; owner ruling 2026-11-07: a significant new feature has a design whatever its size). Request, in the reporter's terms: finding a setting is slow when you do not know which page it is on; he asks for a search, or for all settings in one editable text form that can be copied out, for example to an AI assistant. Requirement: (R1) a user can find any setting without knowing its page; (R2) a user can read every current setting as text and copy it. Writing settings back from text is an option the design rules on, not a requirement. Evidence: the triage return at the head of the branch handoff-body/outside-4244b-triage, measured at main dc0facbae733e874449a7733d8f349964c8c68a0; re-measure at your merge base, its lines are a snapshot. What main has, measured: (a) the options are two menus of pages built from the _OPTION_PAGES and _OPTION_FIELDS registries in custom_components/heatpump_optimizer/config_flow.py; a setting is reachable only by opening its page, and nothing lists or searches fields across pages. (b) The only all-settings text is the config block of Download diagnostics (config_view in custom_components/heatpump_optimizer/diagnostics.py): a JSON file keyed by internal option keys, not by the labels the pages show, redacted through TO_REDACT. (c) The read-only overview page renders text into a flow description through topology.render_text_summary in custom_components/heatpump_optimizer/topology.py; it covers the plant picture and sensor slots, not the settings. (d) Labels live in custom_components/heatpump_optimizer/strings.json and each shipped language under custom_components/heatpump_optimizer/translations/; docs/configuration.md is the per-page reference, in English only. (e) Services that return a response already exist (registered in custom_components/heatpump_optimizer/services.py). Options the design compares, each with what it can and cannot do inside Home Assistant's flow UI: (1) a find page in the options flow: a text field, then a menu of the pages whose field labels, descriptions or keys match, built with async_show_menu and a label dictionary as the two menus already are; can lead the user to the page in the user's own language; cannot filter as the user types, highlight or scroll to the field on the page it opens, or open a collapsed section, and Home Assistant documents no search in a flow menu (the Show menu section of the Home Assistant developer documentation on data entry flows, which names labels, descriptions and sorting only). (2) an index page: one read-only page listing every setting with its page and its current value, rendered as a flow description the way the overview is; can be read and searched with the browser's own find, and copied by selecting; cannot offer a copy button, and whether a long description scrolls and selects well on the mobile app is unmeasured, measure it in the design. (3) settings as text outside the flow: the diagnostics config block given labels and page names, or a response-only service that returns the settings as text in Developer tools; can be copied whole and survives without frontend work; cannot be reached from the Configure dialog, and the diagnostics file is a download, not a view. (4) a docs index: a generated setting-to-page table in docs/configuration.md; can be searched and linked; cannot show the user's own values and is English only. (5) text import, a pasted block that writes options: can change many settings at once; cannot reuse the per-page validators and save rules for free (each page validates its own submit in HeatPumpOptimizerOptionsFlow), so a pasted value either goes through every page's validator and the same _save path or the option is refused, and a paste never clears a key it does not name. The design picks the smallest set that meets R1 and R2 and states why each other option lost. Constraints: every list of pages, fields, labels and values is derived from the registries and the loaded translations, never hand-kept, so a field a later group adds appears with no edit here; text leaves the integration only through the redaction the diagnostics already apply (the price token, the entry name, the location keys), because the stated use is pasting into a third-party assistant; no setting changes meaning, default or page. Structure: custom_components/heatpump_optimizer/config_flow.py is a hot file and tests/structure.py caps class and file growth; the new logic lives in its own module with the flow class holding only the step, and a new tracked file is classified in a measured closure or on the INERT list of tests/closure.py. D12 combination matrix the designer carries, each reachable row with its behaviour and its test, because which settings exist and which are shown differs by install (the when predicates of _OPTION_FIELDS and the conditional pages): plant layout (no valve, mixing valve, each hydronic layout the catalog has) x buffer (none, buffer tank, combi) x hot water (on, off, tankless) x wood or other secondary heat (configured, absent) x indoor sensor (mapped, absent) x zones (one, two) x control surface (each write surface the tree has, modulating and on/off) x cooling (configured, absent) x each optional sensor present and absent, crossed with every shipped language; enumerate with tools/audit/enumerate.py d12-cells. For each row: the find page and the text list a setting if and only if its page shows it for that install, an unmapped optional slot reads as empty and is never dropped or invented, and no row raises. Null control: an install that never opens the new page or calls the new path plans, learns, stores and exports byte-identically to today: goldens unchanged, both claim files byte-identical, entry.options untouched by a read, and the existing diagnostics keys unchanged unless the design adds a key beside them. Perturbation the harness must move under: remove one field row from the registry and the find result and the text both lose it; change one option value and the text changes in that line only. No finder harness: outside report; the designer names in its evidence plan the fixture (the options-flow drive of tests/config_flow_steps.py over the tests/golden.py coordinator scenarios) and the failing test the fixer builds. Order: no after-edge; every other live holder of custom_components/heatpump_optimizer/config_flow.py, the translation files and docs/configuration.md adds or edits fields that a derived index picks up, and orders by hot-file merge. Report D12 gaps outside this scope as Carry: lines.", "resume": {"stage": "not-started", "branch": null, "note": "outside #4244 follow-up comment 7650663069, triaged at handoff-body/outside-4244b-triage"}}

## ROSTER-OPS

Set `EDIT_CHECKOUT` to the roster seat's edit checkout; `HPO_STATE_DIR` is the drain's. Run in this order, each one line.
The first line only extracts the group JSON above into the file `append-group` reads.

```
git fetch origin handoff-body/outside-4244b-triage && git show FETCH_HEAD:TRIAGE.md | grep -m1 '^{"group": "R11-OUTSIDE-SETTINGS-FIND"' > "$HPO_STATE_DIR/r11-outside-settings-find.json"
python3 tools/audit/seat/roster_queue.py enqueue 'append-group R11-OUTSIDE-SETTINGS-FIND '"$HPO_STATE_DIR"'/r11-outside-settings-find.json --reason "outside #4244 follow-up comment 7650663069, a new seam no live group owns (finding a setting across the option pages, and the current settings as text); no after-edge: the index is derived from the option registries, so the other not-started holders of config_flow.py, the translation files and docs/configuration.md add or edit fields it picks up, and order by hot-file merge"' --by orchestrator --edit-checkout "$EDIT_CHECKOUT"
python3 tools/audit/seat/roster_queue.py enqueue 'wire-issue R11-OUTSIDE-SETTINGS-FIND 4244' --by orchestrator --edit-checkout "$EDIT_CHECKOUT"
python3 tools/audit/seat/roster_queue.py enqueue 'set-source R11-OUTSIDE-SETTINGS-FIND outside' --by orchestrator --edit-checkout "$EDIT_CHECKOUT"
python3 tools/audit/seat/roster_queue.py enqueue 'set-after R11-OUTSIDE-SETTINGS-FIND -' --by orchestrator --edit-checkout "$EDIT_CHECKOUT"
```

Notes. The group JSON already carries `issues`, `source` and an empty `after`, so the last three lines write values
the group already has; they are listed because the intake names them, and `set-after ... -` is `roster_edit.py`'s
spelling of no edges. #4244 is also wired to R11-OUTSIDE-WOOD-MASONRY-HEATER; both groups hold it, and the thread
closes on neither alone. No enqueue line was run by this seat; only `op_append_group` and `op_set_after` were
dry-run in process on a scratch roster copy.

## ANSWER

none owed. Comment 7650867898 already says what this ruling decides: its own item, a search and a view of all
settings as text both in the request, triaged and designed before build, no form or date promised, the plan link.

## NEXT

The designer: `python3 tools/audit/seat/cloud_dispatch.py --role designer --group R11-OUTSIDE-SETTINGS-FIND` once
the group is on the roster (it has no predecessor, so `designer.md`'s timing is met at once); then design review;
the fixer only on `Design review: approve`.

## Carry

- Carry: R11-OUTSIDE-SETTINGS-FIND. Today's workaround exists and is not documented as one: Download diagnostics
  holds every current setting under `config` (premise 4). Whether `docs/configuration.md` says so before the feature
  lands is the design's or R11-SEAM-docs's call; this seat changed no text.
- Carry: R11-OUTSIDE-SETTINGS-FIND (D12). `docs/configuration.md` is English only while the option pages ship in six
  languages (premise 4), so a docs-only index would not serve a user reading the pages in another language; the
  brief's option (4) states it.
- Carry: R11-OUTSIDE-SETTINGS-FIND. Premise 7's four unmeasured frontend facts.

## Seat note

While writing this file, a mis-quoted shell heredoc in this seat made the shell try to execute the backticked
spans of this document as commands. It was stopped at premise 10: every span before it was a path or a symbol and
failed as "command not found", plus a read-only `brief_lint.mjs` and `tests/structure.py`, both stopped. The
ROSTER-OPS and NEXT lines were never reached; `origin/handoff/audit-r11-roster` read `16fd7dd14c` before and after,
the working tree was clean, and no dispatch or design ref for this group exists on origin.
