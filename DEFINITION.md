**Severity**: answer two questions apart, then read the table. Rate what was shown, not the worst imaginable.

*Effect*, when it happens, on the household (take the worst that applies):
- **harm**: equipment or building damaged; a safety function off (frost protection, hot-water hygiene, a temperature limit); user data lost for good; no heat or no hot water until someone repairs it; the Home Assistant host unreachable.
- **large**: a room more than 1 °C from what was asked for an hour or more; hot water missing when wanted (below 40 °C at the tap); at least 5 % more cost over a season; the compressor above 6 starts an hour for hours; no plan, or a feature that does not work at all.
- **noticeable**: 0.3 to 1 °C; 1 to 5 % cost; a shown value or message wrong enough to lead to a wrong choice; a task the user can finish only by a detour.
- **none**: below those limits, or no effect shown.

*Reach*:
- **wide**: a common set-up in normal use, and it returns at least weekly in its season or each time the function is used.
- **some**: an uncommon set-up, or a common one less often than weekly.
- **rare**: both, or it needs two independent faults at once, or no path to it in real Home Assistant was shown.
A set-up is common when it differs from the reference plant in at most one level of the D12 matrix. Except for harm, move one step towards rare when it corrects itself within a day or when the household is told and can undo it. Silent faults get no such step.

| | wide | some | rare |
|---|---|---|---|
| harm | critical | critical | high |
| large | high | medium | low |
| noticeable | medium | low | low |
| none | low | low | low |

Not in the product: a test gap (D3) is one level below the fault it would let through, as demonstrated; a class finding (D14) has the level of its worst live instance; a structure finding (D7) is low unless it shows a live effect. Documents (D5, D6) are medium when following the text leads to a noticeable or larger effect, otherwise low. Process (D11, D13): high = an unreviewed or red change reached `main`; medium = a rule the record calls enforced that nothing enforces, a detector without a live control, or a wrong number that decisions rest on; low = the rest; never critical.
