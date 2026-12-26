An edit of "Tank heat loss (learned)" on the options page now counts from the next start, and learning starts again from the new value. The profile store records the setting the rate was learned from (`cooling_configured`); `StandbyCooling` drops the learned rate and its sample count when that differs from the setting in force, on load and on a weekly-snapshot restore. The field's help text says so in all six languages.

Part of #4926

| install / path | result | test |
|---|---|---|
| option edited, 0, 1 and 300 samples stored | new value, 0 samples | features_model.py, #4926 section |
| option unchanged, with and without a tank sensor | learned rate and count kept | same |
| edit, learn, restart; then the old value put back | learned kept; putting back counts as an edit | same |
| `set_thermal_parameters`, then its reload | what is learned afterwards survives | same |
| store from an earlier release, nothing learned | the setting wins | same |
| store from an earlier release, samples learned | learned rate kept; a later edit counts with no sample between | same |
| weekly snapshot from before an edit, or of the same setting | new setting kept, or rate restored | same |
| start with the setting unchanged; first start with an empty store | the store is not written | same |
| combi boiler, swapped tank sensor | no row: the comparison does not read the install type, and another tank's record is not read at all | n/a |

Limits, for the reviewer:
- An edit made on an earlier release, with samples already learned, stays ignored until the next edit: that store does not record which setting it started from.
- A release that changed the default would count as an edit for an install that left the field unset.
- The issue also asks that the options page show the learned value in use. Not done: it needs config_flow.py, outside this part's files. The page now says beforehand that an edit restarts the learning.
- Other settings a learner keeps a value of are not in the new test. The solar settings are not covered. Comfort weight already resets on an edit (tests/features.py, the `reconfigured` case). House and lower-floor heat loss re-anchor by the recorded #86 law, which blends the edit with the measurement instead of restarting; unchanged here. Buffer cooling rate has no options field. COP scale multiplies the configured nominal value.

## Head

05f751bbf42a536aced67f2193b6bb03af4b8e53

## Mutation proof

`PROOF custom_components/heatpump_optimizer/dhw_learning.py:291 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`

By hand, red in tests/features_model.py:
- `and` mutated to `or` in the save condition of `async_restore`: 2 of 694 red, "a start with the setting unchanged leaves the stored document as it was" and "a first start with an empty store writes nothing"
- the save in `async_restore` mutated to `pass`: "an edit after the first start on an older store counts, with no sample between"
- `self.configured = rate` mutated to `pass` in `reset`: "what is learned after set_thermal_parameters survives its reload"
- `== 0` to `== -1` in `superseded`: "an older store with nothing learned gives way to the setting"
- the condition in `apply_payload` mutated back to `rate is not None`: "restoring a snapshot from before an edit keeps the new setting"

## Null control

With the checks written and the production code unchanged, the three edit rows read the old 0.3 at 0, 1 and 300 samples, and four further edit checks failed; the unchanged-option rows passed.

## Unpinned sites

Each is pinned by mutation-autofix; the check that kills each is in the mutation proof above or the table (tests/features_model.py).

- `custom_components/heatpump_optimizer/dhw_learning.py:291 GUARD_OFF`: pinned by mutation-autofix (the line-revert probe on this line is killed; guard off drops every stored rate).
- `custom_components/heatpump_optimizer/dhw_learning.py:310 BOOLOP`: pinned by mutation-autofix (killed by the unchanged-start and empty-store checks; the save condition of async_restore).
- `custom_components/heatpump_optimizer/dhw_learning.py:310 GUARD_OFF`: pinned by mutation-autofix (with the save mutated to pass the older-store check goes red).
- `custom_components/heatpump_optimizer/dhw_learning.py:318 GUARD_OFF`: pinned by mutation-autofix (the older-store rule of superseded).
- `custom_components/heatpump_optimizer/dhw_learning.py:580 BOOLOP`: pinned by mutation-autofix (the snapshot-restore condition).
- `custom_components/heatpump_optimizer/dhw_learning.py:580 GUARD_OFF`: pinned by mutation-autofix (the snapshot checks read the restored rate).

## Figures

none

## Red checks

`mutation`: predicted red on the added unpinned sites above, until mutation-autofix records their pins. The cheaper detector is `ci_predict.py`, which already predicted it at no standing cost; one stale pin it named was removed by hand.
- `tests / mutation` at 05f751bbf42a: red by construction on the 6 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
