# BLOCKED: r11-owner-hacs-admin-services

Seat: fixer-r11-owner-hacs-admin-services, base b622014654b3fb6772feae63a7d012666e6b9af1 (origin/main at dispatch).

Question: The HACS reviewer asks for `async_register_admin_service`, but at the integration's declared minimum Home Assistant (`hacs.json` "homeassistant": "2025.2.0") that helper takes no `supports_response` and its admin handler discards the handler's return value, so seven of the eight admin actions would lose their response data (a `response_variable` call would be refused). Which route should the fix take: (A) raise the `hacs.json` minimum to the first release whose helper forwards `supports_response` and returns the result, and register every admin action through the helper; (B) keep 2025.2.0 and register through the helper where its signature accepts `supports_response`, else through an in-tree wrapper running upstream's own check (context user -> `async_get_user` -> `UnknownUser` / `Unauthorized` on `not is_admin`); or (C) keep 2025.2.0 and gate through the in-tree wrapper only, so the reviewer's named helper is not called?

## Measurements (upstream wheels from PyPI, `homeassistant/helpers/service.py`)

| version | `async_register_admin_service` has `supports_response` | admin handler returns the result |
|---|---|---|
| 2025.2.0 | no (signature: hass, domain, service, service_func, schema) | no (`await result`, returns None) |
| 2025.6.0 | yes (`supports_response: SupportsResponse = SupportsResponse.NONE`) | not read |
| 2025.9.0 | yes | not read |
| 2025.12.0 | yes | not read |
| 2026.12.0 | yes, forwarded to `hass.services.async_register` | yes (`return await task`) |

The first release carrying the parameter lies in 2025.3.0 to 2025.6.0. It is not pinned yet; route A needs it pinned, and the handler return checked at that release.

## Which actions this touches

All sixteen registrations are in `services.async_register_services`. The admin set (writes config-entry options, entity assignment, or learned or stored state) and its `supports_response`:

| action | writes | supports_response |
|---|---|---|
| set_thermal_parameters | entry options | none |
| apply_schedule | entry options | optional |
| apply_topology | entry options | optional |
| assign_entity | entry options (entity assignment), unique_id | optional |
| factory_reset | learned state, stores | optional |
| debug_collect | entry option on `start` (`debugger.async_command`); `stop` finalizes the running collection, not yet read | optional |
| reset_heat_loss_learners | learned state | optional |
| restore_learned_snapshot | learned state | optional |

Only `set_thermal_parameters` registers without a response, so it alone survives the 2025.2.0 helper unchanged.

## Seat's recommendation

A, if the owner accepts dropping Home Assistant releases older than the pinned one: it is the reviewer's literal ask, with one registration path and no version shim. B keeps those releases at the cost of a second path that no test can drive against the 2025.2.0 package. C is the smallest change, but the reviewer named the helper.

No code is pushed. Work resumes on the answer.
