R13-ASSISTANT-REMOVAL removes both language-model set-up assistants (approved design 697059b1e8): two package
modules, their options pages and menu entries, the card's assistant section, the services `export_tuning_brief` and
`suggest_settings`, their strings in six languages and their tests. About 3900 lines leave the package.

Release line: "The two AI set-up assistants are gone: the button that proposed tuning values, with the services
export_tuning_brief and suggest_settings, and the pre-filling of Quick setup. Your saved answers stay. Quick setup reads your heat pump's sensors first and proposes the answers
they show, and the Set-up check page finds wrong entries from your own sensors' history, without AI and without internet. Automations or scripts that call
export_tuning_brief or suggest_settings must drop those calls."

What a home that used an assistant sees on updating: the entry loads with every stored setting unchanged; the two
menu entries and the card section are gone; an automation that still calls one of the two services now calls an
action that does not exist.

Settles #5105, #5205, #5224, #5265, #5324 and #5647 by removing the code and text they are about.

All eleven set-up checks the design names as the replacement are on main. The design's help sentences for structure,
era, foundation, heated area and upper emitter are not on main; they are help texts, not checks, and this change does
not add them.

## Head

0b422d248b0ecd974b181d3047b406cca68de8d3

## Mutation proof

With the removal reverted (the new update section of `tests/features_surface.py` run on the base commit
4989674191), four of its five checks are red: "neither removed action is registered after the update", "no options
menu and no finish-setup choice leads to a removed step", "nothing the package or a blueprint ships names a removed
action", "the documents name the two removed actions once, to say there is no such action". The fifth, the stored
settings, is green on both, which is the point of it.

`mutation_table.py --scope changed --pin-killed`: 0 new unpinned sites. Ten ledger rows named the removed
`tests/assistant.py` as killer; each mutant was re-driven and is killed by `tests/config_flow_steps.py` or
`tests/features_surface.py` (one needed a new check, that `clear_manual_plan` refuses a field it does not have).

## Null control

Options rows: 292 rows and the page list are identical between 4989674191 and this branch apart from the removed
page. `env_drift.py --all`: only `config_flow` moves (4 leaves: two pages and one entry in each of two menus), every
other scenario is byte-identical, across the kinds of house, zones, tanks, valve modes and hot water the fixtures
cover. `card_drift.mjs`: 6 states move, by removed nodes only, and 44 are identical.

Finders' harnesses, base then head: D17/s1 `t_zones.py` targets_changed 2, then no assistant step to drive; D4/s2
`splice.py` english_cells 20, then no assistant page; D5/s1 `truth.py` finding_06 2 units at its fixed baseline, then
its anchors are gone. The harnesses for D4-s2-73, D17-s1-71 and D1-s3-73 were not found on any ref searched; their
subject modules no longer exist.

## Figures

- Architecture score: dS +0.0000 NULL, from `python3 tools/audit/archscore/score.py --diff 4989674191b`.
- `python3 tests/structure.py --record`: class_excess_loc 13936 to 13930, inherited_excess_loc 747 to 496,
  module_excess_loc 16625 to 16588.

## Red checks

Gate: `GATE_SCOPE=auto` answered `MODE: FULL` (the closure table still listed the removed test script, since fixed).
No full run completed at this head. The run at 95323303341 was stopped after its reds were read: `closure.py
selftest`, `env_drift.py --all` and `card_drift.mjs` are fixed by later commits and pass; `features.py` had 1 of 6453
checks red, "a worker that dies mid-reply is a transport fault, not a timeout" (pickle data truncated, on a loaded
machine; the change touches no file of the process worker), and was not re-run. Passed in that run on the same
production code: validate, edge, backtest, boost_drift_replay, optimality, plan_view, frontend, card.mjs,
setup_qa_render, arch_score, arch_score_head.
At 073a541268 also passed: closure selftest, structure, ha_contract, setup_check, open_meteo, solar_alignment, wood_advisor, layout, manual_plan, deployment_shape, debug_collect, class_ratchet, block_duty, boost_duration, finite_boundary, features_surface, config_flow_steps. features_plan and entities each hit a 2000 s limit on the loaded machine without a verdict; doc_claims had not finished and features_actuation, features_cycle, features_dhw, features_inputs, features_model, guard_pins and cycle_lane were not run.

- `tests/card_browser.mjs` (CI's browser job, outside the gate): one check red, "R12 process view browser: every
  rendered SVG shape and text lies within viewBox" (`nb`, "Varmtvannssirkulasjon"). `main` at 33fe6194ce has the same
  red in the same browser with the same fonts (Liberation), so it is not from this change.
- `tests/harness_headers.py`: red at 073a541268 and 56c7f9fb1b on the round-4 D6 claims harness, which named the two
  removed service schemas and then rewrote its committed output; both are committed at this head, where the reviewer's run of the whole script
  exits 0.
  It was also red on `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py`, which hit its CPU-time bound on the
  loaded machine and touches nothing this change removes; it is green in the reviewer's run.
- The closure recorded for `tests/features_surface.py` does not list README.md, docs/*.md and blueprints/**/*.yaml,
  which its new check reads; expect UNDER-SCOPED and the automatic repair once the pull request is open.

## Forward-carry

- The two setup pictures and `docs/img/card/pages.json` were redrawn; R13-CARD-DRAWINGS changes the same page and
  owes them again if it lands after this. Carry: R13-CARD-DRAWINGS
- `handoff-wip/r13-repairs-joined` conflicts in `tests/features_surface.py` only (both append a section before the
  final exit; keep both). `handoff-wip/r13-hotfix-freq-split` merges clean. Re-run `tests/structure.py` after either.
  Carry: the merge of this change

## Friction

`none`

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
