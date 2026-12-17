Design review: approve f60a68b94371bb407f62846e672b3bd2409cccd6

Round 5 is a delta review of 108352785e..f60a68b943: one commit, design.md only, 2 lines changed. Prior settled points carry from 06f9b50dd4, owner acceptance included. There is no code, so vacuous_probe does not apply.

## The privacy point from 06f9b50dd4 is met

- design.md:398 now names the excluded values by kind: entity ids, stored-energy figure, tank volumes, building-model constants, burn-window times and place names. The (a) null-control scan loads any literal from the out-of-tree reference at test time. `git grep` at f60a68b9 finds neither `47.97` nor `750 L`. It also finds no `house_ua`, no `BURN` and no `upper_share`.
- design.md:85 is the only other change in the delta. It replaces three prototype constants (the house-loop flow, the upper-zone share and the ΔT) with descriptions of kind. The dropped list is the same set as before, so the change is a wording change in the same direction as the privacy fix and changes no behaviour.

## Scan of the whole note and the inline mocks at f60a68b9 (the tree holds only design.md)

- No HA entity-id pattern (`sensor.`, `switch.`, `number.`, `climate.` and the like) appears anywhere.
- No kWh or litre figure remains except two generic values: the KPI formula (:106) and the integration's own `DEFAULT_BUFFER_TANK_VOLUME` 35 L (:33-34, :228).
- The numbers left are design parameters, not install values: the clamp [0.03, 1.5] kg/s (:80) and ring opacity 0.6 (:162). The mock figures are synthetic and unchanged since round 4.
- No place name, and no Swedish or other prototype literal, appears.

## Notes for the fixer (carried from 06f9b50dd4)

- The owner's reference install has its valve actuator offline, at a manual position, so it must not be labelled `set`. While the write entity reads offline, show the position as unknown or manual and the state as offline. Add an assertion beside §6(a) 3. Carry: R11-OWNER-SETUP-PROCESS-VIEW (item valve-offline-set)

## Decisions

- Packaging is in-card, and no owner ruling is owed before the fixer.
- The M + L split stays with the orchestrator.
