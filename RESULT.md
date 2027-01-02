INCOMPLETE
# R13-MESSAGE-FORM: preparation

PREP.md beside this file is the build plan. Read at main 33fe6194ce6a, R13-MESSAGE-PATH 0a45ec7175de, R13-SETTINGS-TABLE 76ab98b6155f.

## Findings, by weight
1. The form's choices need the notifier as their owner. An automation cannot read a config entry's options, so hours chosen in the form would change nothing while the blueprint keeps them. Who meets it: every home that sets them. Should: what waits is neither fired nor marked as told. Read; the start of the hours run on a prototype.
2. From the merge on, a home on v12.1 that imports the notification blueprint is rung at night: the import links point at the main branch, and the new blueprint has no quiet hours of its own. Who meets it: whoever imports it before updating. Should: its description names the version it needs, and the group merges close to its release. Read: the links in README.md and docs/automations.md.
3. Two of R13-MESSAGE-PATH's 64 message checks go red when the hours get the blueprint's default 22:00-07:00. Who meets it: the builder. They test the older blueprint's reader, so their homes need empty hours. Run: 64 pass without the change, 62 with it.
4. Without a wake of its own, a message held in the night goes out at the next cycle, 10 to 120 minutes after the hours end. The notifier has one timer, so the two waits share it. Read.
5. "Quiet" already names the pump's silent and off hours, in code and in docs. The form needs another word. Read.
6. The first menu has its tested maximum of 7 entries, so the page goes under "System overview & setup". Read.
7. The roster lists three files for this group. It touches at least const.py, setting_ranges.py, config_flow.py, entry_config.py, messages.py, notifier.py, the texts, the blueprint and four documents. Read.
8. The group has no finding, issue or carry. Both choices of its note are still unbuilt. Read.

## Followed and found right
- Home Assistant ignores an input that a newer blueprint no longer has, so removing the quiet inputs does not break an automation made from it (read in the blueprint component's validation).
- An untouched settings page stores nothing, and an emptied field with a suggested value stores its "emptied" value (read).
- With nothing stored the default hours apply, and only what needs the owner now goes out from 22:00 (run).
- A held notice does not make the notifier's timer spin: `next_s` counts only waits over 0 (read).
- The new tests of PREP.md section 5: run once on the prototype with the 64 older checks and the empty hours of section 6 in `_MpHome`: all 67 pass. They cover the end of the hours, the wake, a restart and the nights the clock changes.

## Unread or unproven
- The rows, the page and the new blueprint: not run.
- The older blueprint beside the form's hours: reasoned, not run. The one open case is the same end for both.
- Whether the two branches in flight conflict with each other: not read.

Left: the older blueprint beside the form at 07:00, the form page on the settings table, and a reader of each language for the texts.
