INCOMPLETE
# R13-MESSAGE-FORM: preparation

PREP.md beside this file is the build plan. Read at main 33fe6194ce6a, R13-MESSAGE-PATH 0a45ec7175de, R13-SETTINGS-TABLE 76ab98b6155f.

## Findings, by weight
1. The group has no finding, issue or carry. Both choices of its note are still unbuilt: today they are inputs of the blueprint, or missing. Read.
2. The choices cannot stay in the blueprint: an automation cannot read a config entry's options. The owner has to be the notifier. Read.
3. Two of R13-MESSAGE-PATH's own night checks go red when the message hours get the blueprint's default 22:00-07:00. Who meets it: the builder. They test the older blueprint's reader, so their homes need empty hours. Run on a prototype.
4. Without a wake of its own, a message held in the night would go out at the next cycle, 10 to 120 minutes after the hours end. The notifier has one timer, so the two waits share it. Read.
5. "Quiet" already names the pump's silent and off hours, in code and in docs. The form needs another word. Read.
6. The first menu has its tested maximum of 7 entries, so the page goes under "System overview & setup". Read.
7. The roster lists three files for this group. It touches at least const.py, setting_ranges.py, config_flow.py, entry_config.py, messages.py, notifier.py, the texts, the blueprint and four documents. Read.

## Followed and found right
- Home Assistant ignores an input that a newer blueprint no longer has, so removing the quiet inputs does not break an automation made from it (read in the blueprint component's validation).
- An untouched settings page stores nothing, and an emptied field with a suggested value stores its "emptied" value (read).

## Unread or unproven
- The rest of the branch's message checks on the prototype: my copy of them stopped at a missing import.
- The rows and the page on the settings table: not run.
- The older blueprint beside the form's hours: not run.

Left: the new tests run on the prototype, the older blueprint beside the form, the translations, the form page run on the settings table.
