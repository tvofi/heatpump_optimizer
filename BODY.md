Every command the optimizer sends to a device now leaves through one function, `write_door.call`. It asks whether the entity can hear the call, makes it, and answers landed, held or owed (ADR-R13-001). A caller records a value only on landed. A lost command is sent again, within a bound per device and day.

Closes #5145

Closes #5181

Closes #5191

Closes #5192

Closes #5193

Closes #5194

Closes #5195

Closes #5213

Closes #5237

Closes #5273

Refs #3800: its three named sites are behind the door. The class stays open, with 17 flagged seams against 19 recorded before.

## What changes for a house

- **A lost command comes back.** A mixing valve or circulation pump that loses its command, by a restart for instance, gets it again at the next step or cycle, at most six times a day. One that never keeps it is sent it once more, then every 6 hours, and the log says so once.
- **A command that met an entity that was away is sent when it is back**, on the next minute. That holds for the power switch, the valve, the compressor frequency, the circulation pumps, the heat curve and its topics. Before, it waited for the next step or cycle.
- **A call that raises is sent again each minute, 15 times in 24 hours, and then with the next step or cycle.** Fifteen is one plan step's minutes. Before, the valve and the frequency were sent again each minute without a limit, the others not at all until the next step or cycle.
- **A person's own change is left alone.** What a signed-in person set on the valve or a pump stays until the plan asks for another value.
- **The heat curve stays inside the household's band** after the entity's step rounds the value, and the record is the value sent.
- **A range that holds no value on the entity's step is not written.** Before, a value under the minimum was sent, which Home Assistant refuses.
- **The set-point Fix button** keeps its notice and says why when the entity could not take the write.
- **A pump command that keeps failing is logged once**, not once a cycle.

## Head

`3ecdffa7a5d554a4a2099fb7b41bebb18a19760f`

## Figures

The finders' harnesses, before at `4989674191b5` and after at the head:

| finding | measured | before | after |
|---|---|---|---|
| D16-s1-06 | minutes of 180 a valve, and a space pump, stay off target after losing a command | 180 and 180 | 0 and 0 |
| D16-s1-06 | the same for the hot-water pump, 75 of them its own demand windows | 180 | 75 |
| D16-s2-02 | minutes a reachable entity holds another value than the plan books, over 40 cells | 548 | 94 |
| D10-s1-01 | warnings in 48 cycles of one failing pump command | 48 | 1 |
| D1-s3-03 | notices cleared with no write delivered, of 2 | 2 | 0 |
| D16-s1-75 | units under the minimum sent, number and climate | 0.1 and 0.1 | nothing is sent |
| D16-s1-75 | units under the minimum sent, night register | 0.5 | 0 |
| D16-s1-76 | K past the band, stored value and °F offset | 0.4 and 0.22 | 0 and 0 |
| D16-s1-77 | writes counted for the day with no call made | 1 | 0 |
| D16-s2-76 | ledger rows for a switch that was away | 1 | 0 |
| D16-s3-78 | publishes sent over a restore in flight | 2 | 0 |

- 80 of the 94 minutes left in D16-s2-02 are the pump's own ten-minute rest after its switch was away. The finder's own repair reads 94 too.
- D16-s2-75: the finder's number, 0.84 K, reads 0 at both ends. The hotfix #5064 had repaired it. What was left is a loop value recorded as sent while the entity was away: 35.5 before, none after. It was read with the finder's harness and one more printed field.
- `d16_s1_twin_findings.py` stops at the head where it subtracts a value that is no longer sent. It was run with that line made to print "not sent".

The reviewer's house, calls sent, before and after:

| house | before | after |
|---|---|---|
| a valve that falls back after each write, 24 h | 1 | 5 |
| a heat curve that refuses, 12 h | 48 | 63 |
| a circulation pump that refuses, 12 h | 48 | 63 |
| a power switch that refuses, 12 h | 24 | 39 |
| a person sets the valve's climate entity, 12 h | 1 | 1 |
| a household automation runs the hot-water pump, 24 h | 5 | 9 |

- the null control: `python3 dev/audit/harnesses/r13_write_door_null.py --before <tree at the base>`
- the checks of this change: `python3 tests/features_actuation.py`
- the class counts: `python3 tests/class_ratchet.py`

## Null control

432 houses over three hours, driven minute by minute through the real coordinator, with devices that take every write: 15234 calls before and the same 15234 after, at the same minutes. The matrix is one floor, two floors and three zone groups; a buffer tank or none; the valve absent, read, and written as a room or a flow target; hot water on or off; the pump's duty observed, controlled or off; the heat curve over a topic, an offset number or a stored number; the compressor frequency and the circulation pumps on every second house. Where the devices lose their values once, 288 of the 432 differ, so the comparison does see a write.

## Known limits

1. **An automation's change counts as a loss.** Only a signed-in person's change is left alone. A household automation that switches the circulation pump is switched back, at most six times a day: 9 commands a day against 5 in the reviewer's house.
2. **A refusal longer than 15 minutes.** After the day's 15 retries the valve and the compressor frequency wait for the next step, so they can be up to 14 minutes later than before once the device answers again. The bound is the plan's.
3. **The arbiter's own slots keep their retry.** A hot-water set-point or mode whose call raises is still tried about once a minute, 743 and 744 calls in 12 hours, as before. Their retry table also holds back a release (D16-s3-01 and its group), so a longer wait there would delay the hand-back until that is repaired. Carry: R13-SEAM-HOLD-LEDGER
4. **A heat curve over a topic and an entity at once.** Where the topic took its value and only the entity did not, the next step sends it, or the topic would be published each minute.

The plan names two pull requests. The change is one here, since the answer of the door is what ties the two halves together.

## Instruments

Six censuses of the package's writes looked for `services.async_call` and would have read one write, the door's own. They now share `tools/audit/classes/service_calls.py`, which knows both spellings, and `enumerate.py d16-writes` lists 10 writers again, as before. The class P11 rule learned one thing: a record made by the door's answer is no seam. Two planted controls show it still flags a record that ignores the answer, and one whose callee does not give it.

A tree check in `tests/entities.py` refuses any other module that makes a service call without a response.

## Mutation proof

@PROOF@

## Architecture score

@ARCH@

No budget is raised. Three fall: `class_excess_loc`, `max_class_loc` and `module_excess_loc`.

## Root cause

Process state (c): the process was followed and did not give the intended result. Round 11 made the valve, the frequency and the arbiter ask whether an entity can hear them, each at its own call, and nothing held the next writer to it: the power switch, the modes and the Fix button did not ask. Countermeasure: one door that asks, and a tree check that refuses a call outside it.

## Unpinned sites

@PINS@

## Red checks

@RED@

## Forward-carry

- The arbiter slots' unbounded retry, limit 3 above, goes to the brief of the hold ledger in `dev/programme/rosters/wave-r13-groups.json` on `handoff/audit-r13-roster`. Carry: R13-SEAM-HOLD-LEDGER

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: `none`
