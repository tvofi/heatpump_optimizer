# Design: R11-D12-CAUSE-LANGUAGE-POLICY

Base `44bcd608243a2333aecde2f6be61460c67f2bc58` (origin/main; no predecessor, `after: none`). Item acc2eb62; the remainder of #3798 (class N-untranslated-splice) moved here from R11-SEAM-SERVICE-ERROR-KEYS. Orchestrator NOTE 3 (inbox, mandate 6893738184 item 2) names the candidate shape: a translated cause per known failure class, and a marked raw fallback for any unknown class. No finder harness: the finding comes from a PR body item. Evidence is the re-measurement below, and step 6 names the failing test.

## The finding, re-measured at base

- `custom_components/heatpump_optimizer/coordinator.py:6767` "tibber_auth_failed" and `:6768` "tibber_fetch_failed" pass `error=reason`. `reason` is English text from `pull_prices` (`custom_components/heatpump_optimizer/price_model.py:895` "No Tibber token configured", `:905` "Tibber API error", `:723` "Tibber API errors", and the 806/824/835/841 entity reasons), or from `coordinator.py:6748` "Error fetching Tibber prices" and `:6751` "Unexpected error fetching prices".
- `coordinator.py:11126` "update_failed" passes `error=str(err)`.
- Sibling, same value: `custom_components/heatpump_optimizer/issues.py:88` "price_feed_stale" splices the same `reason` into the repair description. While last prices still cover now, this repair is the only place a user sees the failure, because no UpdateFailed is raised.
- The sv and de templates in `custom_components/heatpump_optimizer/translations/sv.json` and `translations/de.json` (the exceptions keys and the price_feed_stale issue) end with `{error}`. A Swedish or German user therefore reads an English clause.

**The pin is not the obstacle it was read as.** `tests/features.py:57323` "entity layer's own language" asserts the exception's class and that "sub-step exploded" appears in `str(exc)`. With a message argument, Home Assistant's `str()` of an exception is the **`message`** argument (the English log text documented in `_raise_update_failed`'s docstring), not the rendered translation. The pin reads the log channel. The placeholder is a separate channel. Both alternatives below keep the pin green. The decision is only about what the translated sentence carries.

## Owning seam

`tests/seam_map.json` maps `_fetch_tibber_prices` and `_tibber_fetch_failed` to **fetch**, and `_fail_update_held` to **core**. Only fetch changes code. The cause vocabulary is created where the failure is known, in `pull_prices` and `prices_from_entity_state`/`prices_from_tibber_payload`. `_tibber_fetch_failed` maps the class to a key, and `note_price_outage` passes it to the repair. Core's update_failed catches arbitrary exceptions and has no known class. It takes the marked fallback, which is a template-only change with no core code, so the concern has one owner.

## Shape (recommended: A)

- `pull_prices` returns `('fail', failure)` / `('reauth', failure)`, where the failure is a small frozen value: a **class** (a fixed string) and a **detail** (the English text the log uses today, byte-identical). `str()` of the value returns the detail, so `note_price_outage`'s log lines and the UpdateFailed `message` keep the same bytes.
- Classes, and the keys they select (exceptions key, repair key):

| class | produced at | user-facing placeholders |
|---|---|---|
| no token | price_model.py:895 | none |
| HTTP status (non-auth) | :905 (:918 re-returns the first query's payload class) | `{status}` (digits only) |
| no usable prices | :721, :752 | none |
| no homes | :726 | none |
| entity empty | :835, :841, :880 | none |
| entity no series | :806, :824 | none |
| refused token (auth) | :901, :913 | `{status}` |
| **raw fallback** (unknown) | :723 API errors; coordinator.py:6748, :6751 | `{error}`, marked |

- Exceptions: `tibber_fetch_failed` keeps its name and `{error}` as the raw fallback. Each known class gets its own key in `strings.json` and en/sv/de. `tibber_auth_failed`'s placeholder changes from `{error}` to `{status}`.
- **The mark**: a raw-fallback template says in its own language that what follows is technical detail. Example for sv: "Elpriserna kunde inte hämtas (teknisk detalj): {error}". `update_failed` gets the same mark in en/sv/de. These are the only templates where untranslated text can appear, and each one says so.
- Repair: `note_price_outage` raises price_feed_stale under the same issue id, with the class's translation key. `set_issue` ties the key to the id (`issues.py` "Its ``translation_key`` is its ``issue_id``"), so the fixer either adds an optional key argument to `set_issue` or calls `create_issue` the way `pump_arbiter.py` does. Clearing stays keyed by the id.
- `_raise_update_failed` and `_raise_auth_failed` keep their signatures. There is still one call site per helper in `_tibber_fetch_failed`, with the key computed, so the raise-site count that `_raise_update_failed`'s docstring assigns to `tests/doc_claims.py` does not change.

Flow: pull_prices → failure(class, detail) → `_tibber_fetch_failed` → (key, placeholders) → raise / `note_price_outage` → repair. The log and `message` get the detail. The frontend renders key and placeholders in the viewer's language.

**Invariants:** every log line and every exception `message` is byte-identical; no user-facing placeholder for a known class contains prose; every key has the same placeholder set in strings.json, en, sv and de.

## Alternatives

- **B: keep the English cause (status quo).** Lost: it is the reported defect (sv and de show English prose for all 8 classes), and it keeps #3798 open.
- **C: remove `{error}` from the sv and de templates.** Lost: that gives sv/de/en placeholder sets that differ per language (the key-set map at `tests/features.py:42785` "update_failed" pins one set per key), and the cause disappears from the bridged repair, which is the user's only view of it.
- **D: translate the cause on the backend with Home Assistant's own translation cache.** Lost: that renders in the server's language instead of the viewer's, and it needs a translation load inside the failure path.

## Sibling sites (enumerated)

`grep -nE 'return "fail"|return f?"' custom_components/heatpump_optimizer/price_model.py` and `grep -n 'reason' custom_components/heatpump_optimizer/coordinator.py`, between `_fetch_tibber_prices` and `_tibber_fetch_recovered`: every reason producer is in the table above. `grep -n 'placeholders' custom_components/heatpump_optimizer/*.py` turns up other prose splices, which are out of scope here:
- system_identification_not_armed `{reason}` (button.py). Owner: R11-SEAM-REASON-TEXT-SPLICE.
- solve_worker_fallback `{cause}` (coordinator.py:2236), store_version `{detail}` (store.py:989), and the pump-arbiter ignored-write `{detail}` (pump_arbiter.py:1595). These are not classified here. Carry: #3798, to be measured by its owner before routing.

## D12 matrix

`python3 tools/audit/enumerate.py d12-cells` lists the axes. Note the path: `tools/audit/seat/enumerate.py` does not exist. The fetch path reads only the price source (`entity_priced`), the price entity, the Tibber token, VAT and surcharge, plus whether earlier prices still cover now. Buffer, secondary heat, mixing valve, DHW, control surface, emitters, zones, cooling and every optional sensor are unreachable from it. The null control below covers them in one row.

| source | class | prices still cover now | surface | en / sv / de |
|---|---|---|---|---|
| `PRICE_SOURCE_TIBBER` | no token, HTTP, no usable, no homes | no | exception key | class sentence, no prose placeholder |
| tibber | same | yes | repair, class key | same |
| tibber | refused token | n/a (auth always fails) | auth key `{status}` | translated, reauth starts as today |
| tibber | raw fallback (API errors, network, unexpected) | no / yes | fallback key / repair | marked "technical detail" + English detail |
| `PRICE_SOURCE_ENTITY` | entity empty, no series | no / yes | exception / repair | class sentence |
| entity | raw fallback (unexpected) | no / yes | fallback | marked |
| any | update_failed (core) | n/a | update_failed | marked + `str(err)` |
| all other D12 axes | n/a | n/a | n/a | unreachable; null control |

**Null control:** a successful fetch from either source raises nothing and creates no repair. Unconfigured keys behave exactly as before. Every log line and every exception `message` keeps its bytes (a log-only value is not user-facing). No golden fixture moves, so neither claim file changes.

## Evidence (fixer.md steps 2–4)

- **Failing test** (`tests/features.py`): drive `pull_prices` through each class row with stubbed sessions and entity states, and drive `_tibber_fetch_failed` covered and uncovered. Assert that the key the class selects exists in en/sv/de with the same placeholder set, and that no placeholder value of a known class contains a letter. At base this fails: `error` is set to "No homes found in Tibber data". Extend the key-set map at :42785. Keep the 57323 pin as it is, and add a check that the update_failed placeholder still carries "sub-step exploded", so the cause stays in front of the user.
- **Pins to update, not delete:** `tests/entities.py` around :11949 and :21267 (which read `_tibber_fetch_failed`'s text), and `tests/features.py` :31146–31152 and :31496–31514 (key lookups).
- **Mutation targets:** each class assignment in `price_model.py`, the key selection in `_tibber_fetch_failed`, and the translation key passed by `note_price_outage`. Run the vacuous probe from the round note before handoff.

## Hot files and serial position

`coordinator.py`, `price_model.py`, `issues.py`, `strings.json`, `translations/{en,sv,de}.json`, `tests/features.py`, `tests/entities.py`. Open PRs #4154, #4155, #4175, #4200 and #4206 also touch the translation files. Cut from main, add keys next to the existing ones, and do not reflow the files. No `after` edge. #3798 closes when this group and R11-SEAM-REASON-TEXT-SPLICE have both merged. Receives: acc2eb62 and e1337980. Owes: the #3798 Carry above.
