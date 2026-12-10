# Design: R11-D12-CAUSE-LANGUAGE-POLICY (revise 2, answering design-verdict 41a6f32921)

Base `44bcd608243a2333aecde2f6be61460c67f2bc58` (origin/main; `after: none`, no predecessor head). Previous tips 12dff689ce, c800c4ec2e. Items acc2eb62 and e1337980; this group and R11-SEAM-REASON-TEXT-SPLICE are #3798's only owners. No finder harness: the finding is a PR-body item; the evidence is the re-measurement below and step 6's failing test.

## Answers to verdict 41a6f32921

1. **class-open, comfort_band prose: taken in, with a third site the verdict did not name.** Confirmed at base: `coordinator.py:4256` and `services.py:1281` pass `comfort_band.describe(...)` (`comfort_band.py:306`, a join of the English f-strings at `comfort_band.py:144-260`) into set_temperature_comfort_band_violation and apply_schedule_comfort_band_violation, whose template is exactly `{violations}` in en, sv and de. The third: `coordinator.py:7437` passes the same `describe(found)` as `{problem}` into the comfort_band_contradiction repair (sv/de description at `translations/sv.json:2004`), through `setpoint_check.ConfigNotices.report`, a positional dict the `placeholders=` grep does not match. All three get shape rows, D12 rows and assertions below ("Comfort band"). #3798 then has no site outside this group and R11-SEAM-REASON-TEXT-SPLICE; it stays open until both merge.
2. **Barrier residue for non-exception producers:** stated under "Class barrier", with a second arm that does see the two `{violations}` templates.
3. **Fixer notes:** `supply_hold.py:314` `live.label` (ISSUE_RETURN) is confirmed together with `:275`. `pump_write_ignored` keeps its issue id and clearing, so design/R11-OWNER-FAULT-HOLD's clear still matches.
4. **Owner decision:** unchanged and still open. Dispatch no fixer until the ruling is quoted on an approving verdict. The comfort rows are known classes under A and need nothing else from the ruling. Under B they stay as today and #3798 stays open on them too.

Round-1 answers (three #3798 sites, timeout class, `set_issue` docstring at `custom_components/heatpump_optimizer/issues.py:41`) stand as written at c800c4ec2e.

## Owner decision (the brief: "a decision a PR cannot take")

- **A, recommended.** Each known failure class gets its own translated sentence and no prose placeholder. An unknown class keeps its English text, in a template that says in the reader's language that it is technical detail. Effects the owner should know: tibber_auth_failed loses its English cause and shows the HTTP status instead. update_failed, solve_worker_fallback and tibber_fetch_failed's fallback gain the "technical detail" mark in en as well. The pin's cause stays in front of the user for unknown classes only.
- **B, status quo.** English prose stays in 7 sv and 7 de templates: update_failed, tibber_auth_failed, tibber_fetch_failed, price_feed_stale, solve_worker_fallback, store_version and pump_write_ignored. #3798 stays open on them.
- **C, drop the placeholder in sv and de.** The placeholder sets then differ by language, which the key-set map at `tests/features.py:42785` "update_failed" refuses. Users also lose the cause on the bridged repair, which is their only view of a price outage.

The `tests/features.py:57323` "entity layer's own language" pin holds under all three. It reads `str(exc)`, which is the `message` argument that `_raise_update_failed` passes (`coordinator.py:11143`), not the rendered placeholder. Everything below describes A.

## Owning seams

Each site's change stays inside the module that produces the text. No interface crosses modules except the translation files, which every seam only reads. So no concern is split between owners.

- **fetch** (`tests/seam_map.json`: `_fetch_tibber_prices`, `_tibber_fetch_failed`) owns the price-failure vocabulary in `price_model.py`, `coordinator.py:6734-6768` and `issues.note_price_outage`.
- **core** (`coordinator._fail_update_held`; `_note_worker_fallback` is a module helper under `coordinator.py`) changes templates only. It has no code change.
- **store** (`store.py` `_surface_version`) and **pump_arbiter** (`pump_arbiter.py` `_not_held`) each change the placeholders at one call site. The log line keeps its bytes.

## Shape

| site | class / producer at base | user-facing placeholders after |
|---|---|---|
| price, tibber | no token `price_model.py:895` | none |
| | HTTP status `:905`, `:918` | `{status}` (digits) |
| | no usable prices `:721`, `:752`; no homes `:726` | none |
| | refused token `:901`, `:913` (auth) | `{status}` |
| | **network**: `aiohttp.ClientError` `coordinator.py:6748`, and `TimeoutError` (the `aiohttp.ClientTimeout(total=15)` on the `session.post` at `price_model.py:852`) reaching `:6751` | none |
| | raw fallback: API errors `:723`, any other exception at `:6751` | `{error}`, marked |
| price, entity | empty `:835`, `:841`, `:880`; no series `:806`, `:824` | none |
| price_feed_stale repair | the same classes, through `issues.py:88` | the class's key and placeholders |
| update_failed `coordinator.py:11126` | any exception (core) | `{error}`, marked; template only |
| solve_worker_fallback `coordinator.py:2217` | any `ProcessWorkerUnavailable` (core) | `{cause}`, marked; template only |
| store_version `store.py:942` | saved by a newer release | `{store}` only. A new sibling key carries this sentence. |
| store_version `store.py:976` | major version mismatch | `{store}`, `{stored}`, `{reads}` (digits). This class keeps the `store_version` key. |
| pump_write_ignored `pump_arbiter.py:1562` | one producer: `"{entity}: {observed} (set by the optimizer: {value})"` | `{entity}`, `{observed}`, `{value}` (an entity id and two state values). The prose moves into the template. |
| comfort refusal `coordinator.py:4256`, `services.py:1281` | first `BandViolation` of `found` / `introduced` | its variant key; digit placeholders; `{count}` |
| comfort_band_contradiction `coordinator.py:7437` | first `BandViolation` of the stored config | its variant repair key, same placeholders |

- `pull_prices` returns `('fail'|'reauth', failure)`. The failure is a frozen value with a fixed class string and a detail, which is today's English text byte for byte. `str()` of the failure returns the detail, so the log and the `message` keep their bytes. The network class is chosen by exception type in the two `except` arms at `coordinator.py:6747-6753`. `exc_info=True` stays on the `except Exception` arm, so the log is unchanged.
- **Keys.** tibber_fetch_failed keeps its name and `{error}`, now as the marked fallback. Each known class gets its own exceptions key in `strings.json` and in `translations/{en,sv,de}.json`. tibber_auth_failed changes `{error}` to `{status}`. Each class also gets a matching price_feed_stale repair key under the same issue id. `set_issue` gains an optional translation-key argument whose default is the id. Clearing stays keyed by the id.
- **The mark.** Each template that receives untranslated text contains a fixed phrase per language: en "technical detail", sv "teknisk detalj", de "technisches Detail". The phrase is placed immediately before the placeholder.
- `_surface_version` and `_not_held` take placeholders instead of a prose detail, and they rebuild today's log string from those placeholders. `_raise_update_failed` and `_raise_auth_failed` keep their signatures and keep one call site each in `_tibber_fetch_failed`.

- **Comfort band.** `comfort_band.py` owns the vocabulary. `BandViolation` gains a placeholders field: the numbers its message already formats, as `:g` / integer-hour strings (`minimum`, `maximum`, `target`, `day`, `night`, `value`, `start`, `end`). It also gains a variant: its `code`, with comfort_outside_band split into day and night by `field`, so six variants. `message` and `describe` keep their bytes. Each refusal raises the first violation's variant key, one exceptions key per variant shared by both services, with its placeholders plus `{count}`, the number of violations. Each template ends with a fixed "contradictions in total: {count}" clause, phrased with no plural. The `message` argument stays `describe(...)`, so `str(exc)`, logs and traces keep every violation. The repair keeps the issue id comfort_band_contradiction and its clearing. `ConfigNotices.report` gains the same optional translation-key argument as `set_issue` and passes it through, and the `offending` memory stays `describe(found)`. Each of the six repair variants has the base description with its first sentence replaced by the variant's sentence. Weekend and holiday pairs render like the weekday pair, as the en message does at base. Carry: dismissed: no change to what en states at base.

Flow: producer → (class, detail) → key + placeholders → raise, `create_issue` or `set_issue`. The log and the `message` carry the detail, and the frontend renders the key in the viewer's language.

**Invariants:** every log line and every exception `message` keeps its bytes. A known class has no prose placeholder. Every key has one placeholder set across strings.json, en, sv and de. Every template that receives text from an exception carries the mark in every language.

## Class barrier (`dev/audit/config/bugclasses.json` R11-N-untranslated-splice: "barrier not built; owned by the class's fix PR")

This is the form that `dev/audit/rca/R11-N-untranslated-splice.md` proposes, landed here as an arm in `tests/features.py` beside the key-set map, so no new tracked file is added. The arm does one AST pass over `custom_components/heatpump_optimizer/*.py`. It takes every `translation_placeholders=` and `placeholders=` value, plus every keyword passed to `_raise_update_failed` or `_raise_auth_failed`. It refuses a value that is `str()`, `repr()` or an f-string of a name bound by `except ... as`, followed one assignment hop. The only exceptions are keys whose templates carry the mark in every language. Those are update_failed, the tibber_fetch_failed fallback and solve_worker_fallback. The allowlist is derived from the marked templates, not written as a list.

- **Shown to detect:** at base the arm is red on `coordinator.py:2217` and `:11126`, because sv and de lack the mark. It is green once the marks land. A null control: deleting the sv mark from one template turns the arm red again.
- **Residue, named:** text that passes through a method parameter, such as `_tibber_fetch_failed`'s `reason`, is beyond one hop. Step 6's behavioural test covers it.
- **Second arm, template shape:** refuse any `exceptions` or `issues` template in sv or de whose text is only placeholders and punctuation, unless the key is marked. Enumerator at base: a `json` walk of `translations/{sv,de}.json` matching `^[\s\W]*(\{\w+\}[\s\W]*)+$` prints exactly apply_schedule_comfort_band_violation and set_temperature_comfort_band_violation in each file. Red at base on those, green once the variants land. Null control: restoring one `{violations}` template turns it red.
- **Residue, non-exception producers:** prose built by an ordinary function (such as `describe`) and passed into a template that has text of its own, such as comfort_band_contradiction's `{problem}`. Neither arm sees it. The arm-1 AST does not follow calls, and arm 2 sees prose around the placeholder. Step 6's assertion that no known-class placeholder value contains a letter covers the three comfort sites behaviourally. Any new site of this shape stays open to the next #3798 sweep.
- button.py's system_identification_not_armed `{reason}` (`button.py:183`) is a refusal code, not an exception string, so the arm does not fire on it. That site stays with R11-SEAM-REASON-TEXT-SPLICE.

## Alternatives (code reasons)

Comfort band. **F, keep `{violations}` marked as technical detail:** loses because every variant is a known class whose numbers `BandViolation` already holds, and the config flow already translates its `code` (`strings.json` config/options `error`). **G, one placeholder slot per violation:** HA's placeholders are flat strings, so a list needs either prose or a fixed number of slots, and `violations` returns up to 14 (six rules on the weekday band, four on each of the weekend and holiday pairs). **H, one repair key with every comfort value as digits:** the repair would no longer say which pair contradicts, and the optional weekend/holiday values would need filler text when absent. **I, route the comfort sites to a receivable destination:** none exists. The verdict found no open group, and this seat can push only its design ref.

B and C are covered under "Owner decision". **D, translate on the backend through Home Assistant's translation cache:** it renders in the server's language, not the viewer's, and it puts a translation load inside the failure path. **E, route store and pump to a new group:** this designer can push only its design ref, so it cannot cut the group with `roster_edit.py append-group` or write a carry file. A third owner would also hold #3798 open for two one-site edits.

## Sibling sites

Enumerated with `grep -rn "translation_placeholders\|placeholders=" custom_components/heatpump_optimizer/*.py` (73 lines at base). The barrier arm is the class check over all of them. Every site it refuses at base is a row in the shape table. Sites whose value is an entity id, a number or a code pass the arm. `supply_hold.py:275` `mode.label` is not an exception string. The fixer confirms whether it is translated text and reports it as `Carry: #3798` if it is not.

## D12 matrix

`python3 tools/audit/enumerate.py d12-cells`. Two axes are reachable. The first is the price source: `PRICE_SOURCE_TIBBER`/`PRICE_SOURCE_ENTITY` (`const.py:39-40`), each with prices covering now or not, and with or without auth. The second is the actuated pump write. That axis is reachable only where a pump space setpoint is configured. The store and the worker are setup-independent.

| setup | class | surface | en/sv/de |
|---|---|---|---|
| tibber, uncovered | each known class | exception key | class sentence, no prose |
| tibber, covered | each known class | price_feed_stale class key | same |
| tibber | refused token | auth key `{status}` | translated; reauth as today |
| tibber | network / raw fallback | key, or repair | network: a sentence. Fallback: marked plus English. |
| entity, covered / uncovered | empty, no series, raw | key / repair | sentence, or marked |
| pump setpoint configured | write not held | pump_write_ignored | sentence + entity id + values |
| pump setpoint absent | n/a | none raised | unchanged (null) |
| climate slider / `set_temperature`, any setup | min_above_target, max_below_target (and any stored violation) | comfort variant key | sentence + digits + `{count}` |
| `apply_schedule`, weekday pair | each of the six variants | comfort variant key | same |
| weekend pair configured / absent | its three variants / none (`_pair_violations` returns early) | key / none | same / unchanged (null) |
| holiday pair configured / absent | same | key / none | same / unchanged (null) |
| stored config contradicts, any setup | first variant | comfort_band_contradiction variant repair | sentence + digits + `{count}`; clears as today |
| any | store newer / mismatch | store_version keys | sentence (+ digits) |
| any | worker unusable | solve_worker_fallback | marked plus English |
| any | update_failed | update_failed | marked plus `str(err)` |
| buffer, secondary heat, mixing valve, DHW, emitters, zones, cooling, optional sensors | n/a | n/a | unreachable; null control |

**Null control:** a successful fetch, a store that loads, a held write, a working worker and a consistent comfort band each raise nothing and create no repair. Unconfigured keys behave exactly as before. Logs and `message`s keep their bytes. No golden fixture moves, and neither claim file changes.

## Evidence (fixer.md steps 2–4)

- **Failing test** (`tests/features.py`): drive each table row. Use stubbed sessions and entity states for price, including `TimeoutError`. Drive `_surface_version` through both producers and `_not_held` once. Assert that the key exists in strings/en/sv/de with one placeholder set. Assert that no known-class placeholder value contains a letter, except entity ids and pump state values. Assert that each marked key carries its language's mark. At base, the price row fails with "No homes found in Tibber data" in `error`, and the pump row fails with "set by the optimizer" in `detail`. For comfort: drive `set_temperature(30.0)` on the default band, `apply_schedule` with `day_start_hour 22, day_end_hour 6`, a weekend and a holiday pair, and a stored contradiction through `coordinator._audit_comfort_band` (`coordinator.py:7421`). Assert the variant key, the placeholder set, digits only and `{count}`. At base each fails with "A daytime" or "The heating day" in `violations` / `problem`. Extend the map at `:42785` and keep `:57323` unchanged.
- **Pins to update, not delete:** `tests/entities.py` near :11949 and :21267. `tests/features.py` :31146–31152 and :31496–31514. `tests/finite_boundary.py:3029` "store_version", which accepts the class's key. `tests/features.py:42759` and `:42780` (the `{violations}` sets), and the two raise checks near `:42974` and `:43225`, which accept the variant family. `tests/entities.py:17506-17526`, which accepts the repair variants under the same issue id. `tests/entities.py:12195` reads `describe`, unchanged.
- **Mutation targets:** each class assignment in `price_model.py`, the network branch, key selection in `_tibber_fetch_failed` and `note_price_outage`, each comfort variant's key and placeholder dict, the day/night split, `{count}`, `report`'s key pass-through, the two `_surface_version` keys, `_not_held`'s placeholder dict, and the barrier's except-binding test. Run the round note's vacuous probe before handoff.

## Hot files and serial position

`coordinator.py`, `price_model.py`, `issues.py`, `store.py`, `pump_arbiter.py`, `comfort_band.py`, `services.py`, `setpoint_check.py`, `strings.json`, `translations/{en,sv,de}.json`, `tests/features.py`, `tests/entities.py`, `tests/finite_boundary.py`. Open PRs #4154, #4155, #4175, #4200 and #4206 touch the translation files. The fixer adds keys next to the existing ones and does not reflow. No `after` edge. If the work overruns, the split is: p1 is store, pump and comfort band, which are independent of the ruling's class vocabulary. p2 is price, update_failed, the worker template and the barrier. The barrier goes in p2, because it is red until every mark lands. #3798 closes when this group and R11-SEAM-REASON-TEXT-SPLICE have both merged. Receives acc2eb62 and e1337980. Owes nothing outward.
