# verify-D10-2: votes on 10 findings of D10, audit round 13

Finder harness output and mine are in `runs/`. My harnesses: `v_repairs_realha.py`, `v_feature_off.py`, `v_static.py`, `v_sensors_runtime.py`, `v_scipy_types.sh`, `v_entry_mutation.sh`, `v_gate_gaps.sh`; each header says how to run it. Five non-UTF-8 `._*.py` metadata stubs in the unpacked tree crash the harnesses that read every *.py; those were run unchanged in a copy without the stubs.

Not reachable from this box: community.home-assistant.io and contributors.home-assistant.io. No vote rests on the exact wording of a rule page.

| finding | vote | severity | reproduced | independent |
|---|---|---|---|---|
| D10-s2-01 | verify | medium | 6 raised, 6 after unload, 6 after removal; perturbed 0 (exact) | 8 of 8 after removal and restart; perturbed 0 |
| D10-s2-02 | verify | medium | 3 left, control 0, perturbed 1 (exact) | 3 distinct notices; 7 of 8 off arms; 0 of 2 controls |
| D10-s2-71 | weaken | low | 35 bare, 2 scoped, 6 without entry_id, 1 direct delete, overwritten 1, wipes peer 1; --perturb=scope: 0, 0, distinct ids 2 (the static 35 does not move under it) | 1 row for 2 entries; A's notice returns after B recovers; 1 of 3 clears wipes a peer, for one cycle; 34 bare sites by AST plus setpoint_check.py:83 = 35 |
| D10-s2-72 | verify | low | 4 deletes, 1 re-created; --perturb=keep-on-unload: 0 and 0 (exact) | 1 of 2 kinds loses its Ignore on reload, 0 of 2 on restart |
| D10-s2-73 | verify | low | 42 calls, 4 files, 3 runtime; --perturb=drop-msg: 41 and 2 (exact) | 42; 30 same, 2 differing, 10 not literal |
| D10-s2-74 | weaken | low | header delta 6, rows 5, no-tank delta 2; fix-readme 0, 0, 0; enable-dhw-switches 26 and 0 (exact) | header delta 0 (62 against 62); 0 of 5 conditional sensors unmentioned; no-tank delta 2 |
| D10-s2-75 | verify | low | heading 0, undocumented 2; --perturb=document-cadence: 1 and 0 (exact) | 2 of 2 absent, heading absent |
| D10-s2-76 | unresolved | low | not reproduced: urllib 403 from the proxy, with and without --perturb=add-missing-links | not obtained, same host; in-tree half only: 5 blueprints |
| D10-s3-01 | verify | low | 4; typed arm 0; misuse missed 4 as shipped, 0 typed (exact) | 4; mutation caught 0 as shipped, 1 typed |
| D10-s3-71 | weaken | low | missing py.typed 1, types package 1, import errors 2, anchor checks 0; --perturb: 0, 0, 0 (exact) | 0 import errors with the pinned stubs, 3 without (one is the seeded probe's own import); seeded misuse caught; 0 files check the anchor |

## D10-s2-01: verify, medium

- **Number:** 8
- **Metric:** persistent notices of a removed entry still active in real Home Assistant's issue registry after unload release, async_remove_entry and a save and reload of the registry
- **Method:** v_repairs_realha.py: the integration's own issues/release/async_remove_entry against homeassistant 2026.12.4's real IssueRegistry, no stub; HA's own async_clear_config_entry is called too, as config_entries.py does on removal. The notices are raised through issues.set_issue, and the release is called directly rather than through a whole coordinator shutdown. load1 1.5-5.9, thread_factor 1.00; counts, so contention does not move them.
- **Attacks:** Stub artefact? No: real registry gives the same. Does a restart drop them? No, 8 of 8 come back active. Does HA's removal clear them? No: the calls pass no config_entry_id. Null control: a non-persistent notice (price_feed_stale) is gone at unload. Perturbation (clear at removal): 0. The finder's 6 is an undercount: accuracy_drift and dhw_disinfection_switch_lost_* persist too; solve_worker_fallback does not, the unload deletes it. What the house does: nothing wrong, no actuation; the household keeps a notice about an installation that is gone, for each that stood at removal (rarely more than one or two), once per removal. Workaround: Ignore; adding the integration again clears some. Medium by COMMON.md's scale (visible, with a workaround). Not the same fault as D10-s2-02 (there the entry lives on), same missing owner-side clear.
- **Reproduced:** 6 raised, 6 after unload, 6 after removal; perturbed 0 (exact)
- **Independent:** 8 of 8 after removal and restart; perturbed 0
- **Reachable:** yes: removing the integration while a persistent notice stands, executed on real Home Assistant
- **Class:** N-uncleared-issue
- **Seam rule enumerates:** yes: the grep prints 9 sites (is_persistent=True included); 8 leak, solve_worker_fallback (coordinator.py:1606) is cleared by the unload

## D10-s2-02: verify, medium

- **Number:** 3
- **Metric:** distinct persistent notices still up after 12 input cycles and one full _async_update_data on an entry whose feature is off, the notice restored as after a restart with no holder
- **Method:** v_feature_off.py: 8 feature-off arms and 2 controls, one entry id per arm, every clear_issue call traced; 10 full production cycles ran with offline prices. load1 1.5-5.9, thread_factor 1.00; counts, so contention does not move them.
- **Attacks:** First run of this harness was void: arms shared a stored last_cycle through one entry id and a control failed; repaired, both controls now clear. Leave-one-out: 7 of 8 arms stay. The exception is a tank that reaches the disinfection temperature by another heat source with a probe: 'unreachable' clears then even with the feature off. Turning hot water off altogether also leaves both disinfection notices. 'Unverified' has no clear at all without a tank probe. Perturbation: finder's goes to 1 as stated. README 'Repair notices' promises 'Each clears itself once the cause is gone', so the text is false here. The house does nothing wrong; the household is told to act on a feature it switched off, until it presses Ignore. The unload keeps persistent notices by design; what is missing is a clear in the disabled branch. freq_watchdog, the control, has one. Related to D10-s2-01.
- **Reproduced:** 3 left, control 0, perturbed 1 (exact)
- **Independent:** 3 distinct notices; 7 of 8 off arms; 0 of 2 controls
- **Reachable:** yes: options change and reload; measured on the stub registry, whose create/delete behaviour matched the real one in v_repairs_realha.py
- **Class:** N-uncleared-issue
- **Seam rule enumerates:** partly: it lists the 9 persistent writers, not the off-switch of each feature; a fixer must pair each writer with its option by hand

## D10-s2-71: weaken, low

- **Number:** 1
- **Metric:** registry rows left when two entries raise the same notice (2 wanted), and notices of the other entry lost for good when one recovers
- **Method:** v_repairs_realha.py on the real registry (two holders of one id, recovery of one, the repair flow's clear, the peer's next cycle); v_static.py censuses the id expressions. load1 1.5-5.9, thread_factor 1.00; counts, so contention does not move them.
- **Attacks:** The overwrite is real: 2 entries, 1 row, the last one shown. But issues.py keeps both holders, and when B recovers A's notice is put back, so nothing is lost for good. The '3 clears wipe all entries' is 1: repairs.py:106 and :146 clear the offer notice, raised once per Home Assistant, not per entry; repairs.py:74 does drop a peer's set-point notice, and the peer's next check raises it again (rows 0, then 1). Of the sites with no entry_id, fault_hold clears only when no entry holds, and setup_history and plan-breach ids carry the entry id in the id. Ids naming an entity, slot or store are not per entry either. So 35 counts a code shape, not 35 defects. Needs two heat pumps in one Home Assistant; no actuation changes. Weakened from medium to low for that reach and the self-repair.
- **Reproduced:** 35 bare, 2 scoped, 6 without entry_id, 1 direct delete, overwritten 1, wipes peer 1; --perturb=scope: 0, 0, distinct ids 2 (the static 35 does not move under it)
- **Independent:** 1 row for 2 entries; A's notice returns after B recovers; 1 of 3 clears wipes a peer, for one cycle; 34 bare sites by AST plus setpoint_check.py:83 = 35
- **Reachable:** yes, only with two or more entries; executed on real Home Assistant's registry
- **Class:** new; nearest N-shared-config (state shared across owners)
- **Seam rule enumerates:** over-enumerates: it lists every bare id, the domain-wide and entity-keyed ones included

## D10-s2-72: verify, low

- **Number:** 1
- **Metric:** notice kinds whose Ignore is lost by an unload and re-raise but kept by a restart
- **Method:** v_repairs_realha.py: raise, async_ignore_issue, then release and raise again, against save, reload and raise again, on the real registry. load1 1.5-5.9, thread_factor 1.00; counts, so contention does not move them.
- **Attacks:** Consequence sought beyond the delete count: an ignored non-persistent notice (price_feed_stale) comes back un-ignored after a reload, so after every options save, and stays ignored over a restart; a persistent one (solve_failures) keeps its Ignore both ways. That is the defect. setup_history.async_repairs states the same reason for naming no holder, so the code knows it. Deleting while an entry is disabled or removed is right, and the peer re-creation is the intended hand-back; of the finder's 4 deletes those are not defects as such. The rule page's exact words on unload could not be read here (host not allowed), so the vote rests on the lost Ignore, not on the rule.
- **Reproduced:** 4 deletes, 1 re-created; --perturb=keep-on-unload: 0 and 0 (exact)
- **Independent:** 1 of 2 kinds loses its Ignore on reload, 0 of 2 on restart
- **Reachable:** yes: any options save reloads the entry; executed on real Home Assistant's registry
- **Class:** new; nearest N-uncleared-issue (its opposite: cleared while the cause stands)
- **Seam rule enumerates:** no: the command prints counts, not the seams; grep for issues.release, note_plan_breaches(..., None) and _clear_worker_fallback does

## D10-s2-73: verify, low

- **Number:** 42
- **Metric:** HomeAssistantError-family constructions carrying translation_domain, translation_key and a positional message
- **Method:** v_static.py: own AST census, each message compared with strings.json; v_exc_realha.txt: the real HomeAssistantError with and without a message. load1 1.5-5.9, thread_factor 1.00; counts, so contention does not move them.
- **Attacks:** Count holds: 42 of 42, 0 with the key only. Consequence: none for a household; the real exception carries translation_key either way, so the interface can translate. What is lost is the single source: str(err), used in logs, is the second copy. Of 42, 30 copies equal strings.json, 10 are not literals, 2 differ (button.py:148, debugger.py:1122: shorter than the translated text). The rule page could not be read (host not allowed); a search snippet of Home Assistant's docs describes a pylint check for giving both, unconfirmed at source. Hygiene, not a bug.
- **Reproduced:** 42 calls, 4 files, 3 runtime; --perturb=drop-msg: 41 and 2 (exact)
- **Independent:** 42; 30 same, 2 differing, 10 not literal
- **Reachable:** yes: each site is a production raise; no user-visible effect found
- **Class:** new; nearest I5 (a second copy that can drift)
- **Seam rule enumerates:** yes as a count; v_static.py and the harness census agree at 42, but the command does not print the lines

## D10-s2-74: weaken, low

- **Number:** 2
- **Metric:** entities disabled by default without a tank beyond the README's 'six more', plus sensors missing from README in any form, plus header minus sensors a plain install creates
- **Method:** v_sensors_runtime.py: async_setup_entry of six platforms under two own configurations; v_static.py: names from strings.json against the section's rows and prose. load1 1.5-5.9, thread_factor 1.00; counts, so contention does not move them.
- **Attacks:** The headline 6 is wrong: the header counts what every install creates, as the section says, and a plain install creates 62. The gate pins it (doc_claims.py:2436, entities.py:706), and v_gate_gaps.sh shows a header changed by one fails it (base 19 failing checks, 20 with the change), so writing 68 would turn the gate red. The five sensors without a row are named in the same section with the setting that creates each (README.md:498-503). What stands: 'six more are disabled by default too' omits switch.dhw_boost and switch.block_dhw, 8 against 6; README.md:711 does say those two are disabled without a tank, and the reason given there fits only the six sensors. One sentence to correct. Hygiene.
- **Reproduced:** header delta 6, rows 5, no-tank delta 2; fix-readme 0, 0, 0; enable-dhw-switches 26 and 0 (exact)
- **Independent:** header delta 0 (62 against 62); 0 of 5 conditional sensors unmentioned; no-tank delta 2
- **Reachable:** yes: documentation as read by a user
- **Class:** I5
- **Seam rule enumerates:** no: it compares with the 68 names in strings.json, which include the conditional ones the README treats apart

## D10-s2-75: verify, low

- **Number:** 2
- **Metric:** Open-Meteo cadence constants (20 min between requests, 90 min observation age) stated on no line of README.md or docs/*.md
- **Method:** v_static.py: every line naming 20 or 90 minutes in any wording, read one by one, and every line naming Open-Meteo beside a cadence word. load1 1.5-5.9, thread_factor 1.00; counts, so contention does not move them.
- **Attacks:** No line gives either number for Open-Meteo; the 20 and 90 minute lines concern disinfection, circulation, stale plans and others. No 'Data updates' heading among README's headings. Limits of the claim: the interval is documented (docs/configuration.md 'Recalculate every', 30 min), the price refresh and the services contacted under README 'Data and privacy', and how-it-works.md:798-799 gives the Open-Meteo endpoints. So the information is scattered and two internal limits are missing; nothing is false. The rule page could not be read (host not allowed), so whether it requires the heading is not confirmed. Hygiene.
- **Reproduced:** heading 0, undocumented 2; --perturb=document-cadence: 1 and 0 (exact)
- **Independent:** 2 of 2 absent, heading absent
- **Reachable:** yes: documentation; the throttle runs whenever Open-Meteo is selected
- **Class:** I5
- **Seam rule enumerates:** yes for the two constants; the only other OPEN_METEO_* duration is a 15 s request timeout

## D10-s2-76: unresolved, low

- **Number:** not measurable here: the forum host is refused by this box's network policy (HTTP 403)
- **Metric:** blueprints under blueprints/automation/ whose file name is absent from the forum topic's posts
- **Method:** Finder's harness run twice, both stopped at the fetch; a second fetch route failed on the same host; a web search returned the topic's title but no link list.
- **Attacks:** Checked in the tree: 5 blueprints exist, and the register row does say the topic 'links every one of those blueprints', verified 2026-09-16, and that no gate can see the listing. The number of links in the topic was not obtained, so 2 absent is neither confirmed nor refuted. The judge needs a box that may reach community.home-assistant.io. If true: one false sentence in a compliance register; each blueprint is still importable from the README link. Hygiene.
- **Reproduced:** not reproduced: urllib 403 from the proxy, with and without --perturb=add-missing-links
- **Independent:** not obtained, same host; in-tree half only: 5 blueprints
- **Reachable:** yes if true: a reader of the register or the forum topic
- **Class:** I5
- **Seam rule enumerates:** the command is the right enumeration, but needs the network

## D10-s3-01: verify, low

- **Number:** 4
- **Metric:** annotated class fields, self.<x> included, whose name ends in 'entry' and whose annotation is Any, object or bare ConfigEntry
- **Method:** v_static.py: own AST census; v_entry_mutation.sh: a one-line production mutation under mypy --strict (homeassistant 2026.12.4, mypy 2.4.1) as shipped and with away.py's field typed. load1 1.5-5.9, thread_factor 1.00; counts, so contention does not move them.
- **Attacks:** Same four fields from a wider net. Test-gap mutation: away.py:527 `coord.entry.entry_id` -> `entry_idd` gives 0 errors as shipped, 1 with the field typed; the clean tree gives 0. So the typing lane misses an entry misuse through these fields. The register row says every 'attribute annotation is typed' with the entry type, which is false at 4 sites. No household effect: a wrong attribute read is not present today. Typing pump_arbiter's field costs one narrowing (early_cutoff.py:373). Null control: coordinator.config_entry, typed, is not counted.
- **Reproduced:** 4; typed arm 0; misuse missed 4 as shipped, 0 typed (exact)
- **Independent:** 4; mutation caught 0 as shipped, 1 typed
- **Reachable:** yes: all four are production classes, and the entry passes through them; developer-facing
- **Class:** new; nearest I5 (the register row)
- **Seam rule enumerates:** yes: the harness prints the four lines, and the wider census finds no fifth

## D10-s3-71: weaken, low

- **Number:** 0
- **Metric:** mypy --strict import errors on scipy over the whole package with the project's pinned typing toolchain
- **Method:** v_scipy_types.sh: the whole package with the pinned scipy-stubs and without them, plus a seeded misuse of scipy.optimize.minimize; search of tests/ and tools/ for the anchor. load1 1.5-5.9, thread_factor 1.00; counts, so contention does not move them.
- **Attacks:** The facts hold: scipy ships no py.typed, and without stubs it is untyped. The conclusion does not: with the pinned scipy-stubs there are 0 import errors and the seeded misuse is reported, which is what the rule is for, and mypy's own hint names scipy-stubs as the package to install. The register row says so openly ('scipy is covered by scipy-stubs'), so it hides nothing. The 2 errors come from running mypy in the runtime environment, which no lane does. Whether the rule accepts only a 'types-' package could not be read (host not allowed). What stands: 'untyped_requirements=0' occurs nowhere in tests/ or tools/, so no check guards it: the one-line mutation quality_scale.yaml 'untyped_requirements=0' to 7 adds 0 failing checks in doc_claims.py, where 'qs_py_typed_files=1' to 7 adds 1 (v_gate_gaps.sh; its arms are no git repositories, so 19 checks fail alike in all). Hygiene, not a bug.
- **Reproduced:** missing py.typed 1, types package 1, import errors 2, anchor checks 0; --perturb: 0, 0, 0 (exact)
- **Independent:** 0 import errors with the pinned stubs, 3 without (one is the seeded probe's own import); seeded misuse caught; 0 files check the anchor
- **Reachable:** developer-facing only; no runtime effect
- **Class:** I5
- **Seam rule enumerates:** yes for requirements (numpy, scipy); it does not list the register's other anchors
