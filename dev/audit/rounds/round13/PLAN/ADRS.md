# Decisions of the round 13 plan

Each record: context, decision, alternatives, consequences, scenarios served (VIEWS.md). A record that fixes the shape of a group is its approved design; groups marked `(d)` in GROUPS.md still owe a design note, which may fill in a record here but not reverse it. File names are under `custom_components/heatpump_optimizer/` unless they start with `tests/`, `tools/`, `docs/` or `dev/`.

## ADR-R13-001: one write door, one hold ledger

**Context.** Commands leave through a dozen hand-written service calls. Five of them record the value before the call succeeds, some send off the entity's step, and nine verified bugs leave a device on the optimizer's last value after an exit. Eight tables in `off_restore.py` register what must be given back, and two more sit beside them.
**Decision.** A single `send` rounds to the entity's grid inside its band, asks whether the command can arrive, calls, and records only then. It answers landed, held or owed. A lost command is sent again within a bound per entity and day, and a person is told when the bound is spent. Every hold is one ledger entry (entity, value before, value written); one table says which exit (off, unload, stale plan, stop, removal, failed restore) gives which hold back. A tree check refuses a service call outside the door.
**Alternatives.** Repairing the 29 sites one by one: the next new write opens the class again. Home Assistant scenes as the ledger: they do not survive a restart. One fixed grace for all devices: a heat curve behind a slow cloud and a local relay differ by minutes.
**Consequences.** One store migration. Pause waits for the ledger, because Off must give everything back first. Grace stays per device. A missing reading never triggers a second send. The heat curve keeps its daily budget in front of the door. R13-SAFE-STOP adds the case where nothing of ours runs any more: an off order that expires by itself, in houses with a timed switch; the others are told they are not covered. Both hotfixes in flight edit the same file, so the door starts after them.
**Serves** S3, S4, S10, S15.

## ADR-R13-002: one pass per step, one record of what the house can do

**Context.** Several tickers write at different moments of the same quarter, so a value can come from the step before. Each row function asks the configuration again whether there is a switch, hot water or a driven curve, and two answers can differ.
**Decision.** One ticker in the cycle's own order. One frozen record of the house's reach (hot water, switch, modes, driven curve), built once per pass and read by every row function. A started disinfection finishes inside the same pass. The power loop moves to a module of its own first and is changed afterwards. Its default for a pump that runs above plan: tell the planner the lowest level this pump holds on its step, so that the plan stops asking for less. A write one step under the water temperature is allowed only where the pump's stop hysteresis is read and wider.
**Alternatives.** Keeping the tickers and ordering them by comment: this is how three stale-step bugs came about. A feedback write for every pump: four design notes failed on measured rows.
**Consequences.** The design of the power loop is limited to two reviews; after that the default alone is built. The learners that share the commanded split need a control of their own.
**Serves** S4, S8, S10.

## ADR-R13-003: one timed wish

**Context.** Boost, away, the manual plan and room sources each keep their own end time, store and restart rule. Pause, the thermostat, the two comfort buttons and hot water by a chosen time would make eight.
**Decision.** `wishes.py` owns one record: what, which zone, value, until when, asked by whom. One store, one answer to `has it ended`, one timer for the end, settled when loaded. What is published, booked and written comes from one overlay of that record. Only a measured room at the house's own lowest temperature ends a pause, never the frost hold by outdoor temperature.
**Alternatives.** A helper library for end times with the stores left apart: it keeps four restart rules. Moving the manual plan at once: it survives a restart today and has its own editor, so it moves in round 14.
**Consequences.** Boost and away move first, each in a pull request of its own, with their behaviour tests unchanged. A person turning a room's own thermostat becomes a wish too, which the n-zone model needs.
**Serves** S8, S12, S13.

## ADR-R13-004: a wish moves the floor, never the weight

**Context.** Turning the thermostat today writes an option and reloads the integration, and the plan reads it as a new setting. The older idea was to raise the comfort weight.
**Decision.** A wish for a room moves that zone's floor and target per step for the chosen time. The array is zone by step from the first day. The comfort weight is never touched by a wish. The reference the savings are counted against holds the same wish. The card and the new action give an end. A call without an end, as automations make it today, keeps its meaning: the value stays.
**Alternatives.** A higher weight: the effect depends on the price level and cannot be promised to a person. An option change as today: it has no end and teaches the comfort learner something false.
**Consequences.** The answer can say when the room gets there and what it costs. Slow slabs will sometimes answer `not before tomorrow`. A stored value from before the update stays quiet.
**Serves** S2, S9, S12.

## ADR-R13-005: one objective row, one solve record, one list of limits

**Context.** The scalar and the batched objective are two spellings. Stages save and restore attributes on the solver. The plan and the what-if build their limits separately, and the what-if leaves out manual pins, the fuse, the learned capacity, free heat and room sources. Heat left in a store has more than one price.
**Decision.** The scalar objective is row 0 of the batch. A solve returns one frozen record: plan, status, score, walk, end state. One builder makes the limits for plan and what-if, and each limit carries its reason. A pin answers for itself whether it is on, off, and what to release for a given breach. Heat left in any store has one price, and the comfort terms have one reference price per currency.
**Alternatives.** Leaving the objective until the record has settled for a round: two high-effect findings would wait. Returning only the raw result and building the published form outside the worker: the worker would ship more data; not before it is measured.
**Consequences.** Plans move in R13-SEAM-OBJECTIVE, once. The reference price per currency goes ahead of it in R13-COMFORT-MONEY, because its fault is of high effect and it is one factor, not a new descent: every house that does not pay in SEK gets a different plan there, and the release note says so. Those houses move twice, houses with SEK once. The price level of the end credit failed two backtests before; it is the last commit of its group and can be left out without touching the rest.
**Serves** S1, S2, S9, S11.

## ADR-R13-006: one step kernel, one steady house, one input record

**Context.** The unvalved drive is written three times, the steady state of a house twice more in the experiment and the valve solver. This is the whole of `duplication_copies`. A high finding (two floors behind a valve, one with two kinds of emitter: every solve crashes) sits in one of the copies.
**Decision.** One drive, one steady house, used by plan, valve solver and experiment. Then the step takes the record it builds inside today and returns its side results as one record. The experiment keeps one fit.
**Alternatives.** Repairing the crash in all copies: it is done first, as a hotfix, because the kernel takes longer. Merging the experiment's own slab line too: it changes the last bit of the result, so it stays and is named in the code.
**Consequences.** Results stay equal to the last bit over the plant matrix; that is the acceptance test. About 250 call sites in tests move with the input record. About 400 lines of a fit only the tests use are deleted, and every check lost with them is listed by name.
**Serves** S6, S8, S11.

## ADR-R13-007: speed first, one limit

**Context.** A two-zone house with a small tank behind a valve takes 197 s on a Pi 4 at the baseline. The room law, the what-if page and the new objective all add solves. Two limits are in force: 60 s on a Pi 4 and an older 30 s on the test box.
**Decision.** One limit: 60 s on a Pi 4, the box figure derived from it. The valved walk becomes one array operation. A solve after a changed limit starts from the plan in hand. One quick solve (today's plan, one start) serves the what-if page, the wish's answer and the room ceilings. Time is judged per kind of house, not over the sweep.
**Alternatives.** A coarser step for the slow kind: it moves that house's plan. Fewer starts for all: it costs money in the houses that are fast already.
**Consequences.** Re-measure first: two merged changes made a step cheaper after the baseline. If one kind stays above the limit, the objective's second descent is dropped for that kind and the page says `rough`. Aim beside the limit: a what-if answer under 10 s on a Pi 4 in every kind of house, 9 s for the quick solve, paid for here, and 1 s for everything around it, paid for by the page. The thermostat does not wait for the quick solve: until it is there, the answer to a wish takes an ordinary solve. One row per kind of house checks it: a kind under 9 s stays there, a kind above it is listed with its figure, which may only fall. Two groups carry this: R13-SEAM-SPEED the walk, R13-QUICK-SOLVE the solves on top, after the solve record, because both rewrite the same descents.
**Serves** S1, S11, S12.

## ADR-R13-008: the plan's word is not a measurement

**Context.** Learners book what was asked for as if it had happened, several with their own rule for when to learn. A learned value without samples still beats a better first guess. The first figure for an emitter comes from a nameplate that is 3 to 10 times what was measured.
**Decision.** Each interval gets one answer: seen, asked by the plan, or unknown. Where a sensor can see the interval, only `seen` teaches. Where no such sensor exists, the plan's word stays as the weakest evidence, as the documentation promises, and gives way to the first measurement; hot water switched off is a known split. One declaration per learner names its keys, sensors, anchor and count. A value with no samples gives way. The first figure of an emitter comes from the house's own loss and design temperature. One judgement says whether a room sensor reads the room, and both the placement warning and the learners use it.
**Alternatives.** Better weights inside each learner: it leaves eleven rules. A separate test for the placement warning: the warning and the learners could then disagree.
**Consequences.** Houses with slow counters learn more slowly; a house with only an indoor sensor learns as today, which is the control. Plans move in houses with known emitters. The judgement must stay silent for a boost, airing, a stove, strong sun and a light house.
**Serves** S7, S8.

## ADR-R13-009: one table of settings, one answer to the next sensor

**Context.** Range, unit, default, page and dependency of a setting are written in the form, the service, the learners and the store. Three rankings and a typed word each name a different next sensor.
**Decision.** One table of settings as data that form, services, learners and store read, with one judge of the configuration a save would leave, on every door. One function ranks every optional input with its gain, what is lost without it, and whether that is measured. The old assistant goes as its approved design says; the help page follows in its approved form, without AI.
**Alternatives.** Generating the form code from a schema: harder to read and a second language. Keeping the money ranking and the model ranking side by side: this is the fault.
**Consequences.** All 293 option rows must come out equal in key, order, default, widget and group. The removal goes first because it takes lines out of every file the others edit. Everyone in the home may read the help page (ruled 1 January).
**Serves** S13, S15.

## ADR-R13-010: feeds and lifecycle leave the hub

**Context.** The coordinator holds 99 attributes; weather, price, snow and outage state is written from several places. A dead weather feed is filled with 5 degrees by more than one reader. Saves and loads race at unload.
**Decision.** One object per feed holds the rows, when they went stale, and the one answer to what the plan stands on. A store asks for its document when it saves, after the read has landed; each last save runs once, at unload and at stop. An await of the cycle returns only if the entry still lives in the same mode. The process worker moves out, and room readings stop loading solver arithmetic. One table says when an optional sensor is read, and answers with value, age and whether it can be true.
The save that asks for its document goes ahead as R13-FIX-STORE-SAVE, and the choice of the home with a subscription as R13-FIX-TIBBER-HOME; both in the form decided here.
**Alternatives.** Moving the 43 registries back into the hub: it makes the largest class larger. A registry every module signs into: weighed again in round 14 when a missed clear has been measured.
**Consequences.** Every row of the sensor table is tested both ways, because a wrong row hides a real sensor.
**Serves** S5, S7, S15.

## ADR-R13-011: a notice lives as long as its cause, one sentence for the house

**Context.** Notices are raised in checks and cleared elsewhere or never. Entities decide their availability in five mixins. The saving is one figure nobody can take apart.
**Decision.** Checks return findings; one place raises them, keeps them over a reload, and clears each at the first settled cycle that does not raise it again. One table gives event or notice, urgency, group, text and button, and the phone messages read it. One line says how the house is, written in one place and printed by the card; a stale input gives `cannot see`, never `well`. An entity's gate is one declaration. The saving is shown in parts that sum to today's total to the cent. A bounded record of two weeks feeds the look-back page.
The messages' choices in the form are rows of the settings table, so they come after it as R13-MESSAGE-FORM.
**Alternatives.** Keeping the repair of D6-s6-03 as it is: its test stays and must hold, but its mechanism writes from a check. A score as the front figure: it moves to the health page.
**Consequences.** New entities appear after the update, and plan sensors are unavailable in Off. Users of the old blueprints could get double messages; the note comes first.
**Serves** S5, S9, S14, S15.

## ADR-R13-012: card helpers before the house, no split this round

**Context.** Fifteen groups edit the one card file, which holds 24,129 lines. The approved house card would copy today's helpers again.
**Decision.** Helpers and one locale-aware formatter first. Then the house card in its own approved steps, each shipping alone: one zone and two floors first, zone groups after the zones are published. No split of the file in round 13. Splitting it, texts first, is the first move of round 14.
**Alternatives.** Splitting before the house: two weeks of rebases for fifteen groups. Never splitting: the file grows again with six pages.
**Consequences.** The locale replaces the decimal point in the approved pictures: 21.5 becomes 21,5 for a Swedish reader. What-if, look-back and the family view are parts of the same card.
**Serves** S9, S12, S13, S15.

## ADR-R13-013: one zone per room, as designed

**Context.** The owner wants the full n-zone model in this round. Parts 1 to 3 have an approved design; main has since gained an emitter learner per zone, which the design did not know.
**Decision.** Publish the zones first, for the card. Finish the one engine. Then the room law in shadow, actuation through the door with holds in the ledger, and last the form that opens it to users. Houses behind a valve use main's learner; what is missing is the proof. The old prototype branches are not merged.
**Alternatives.** A second engine for rooms: refused, one engine is the point. Waiting for the valve houses before the rest: it makes all others wait for one proof.
**Consequences.** Room control waits for the thermostat (a turned room thermostat must change the plan, not only be stored) and for the power loop (both move the flow set point). Seven shadow days of ten pass before the first write in a house, so a live house shows control a week after the release. Of the design's four open decisions three are ruled as it proposed; the fourth, valves without a thermostat, went the other way and is ADR-R13-019.
**Serves** S8, S9, S10.

## ADR-R13-014: honest counters first

**Context.** Some counters do not see what they claim (private reads through a dotted name or a view, protocol declarations counted as functions). The score could then move without the code moving.
**Decision.** R13-MEASURES-HONEST corrects the counters in the first wave. It is not made an edge before every scored move, which would cost 17 hours: when it lands, baseline and predictions are read again. No move of this plan takes credit for a counter that moves there. New rows are first values. An existing row that rises needs the owner's word before the push.
**Alternatives.** Correcting them at the end: every move would be judged by the old reading and then again.
**Consequences.** Baseline and end are both read with the corrected counters, the weights and the calibration are untouched. Three repairs edit `archscore/counters.py`, which a plan may not do on its own word: the owner has agreed (1 January).
**Serves** S15, S16.

## ADR-R13-015: a check that did nothing is red, records are read in one place

**Context.** 24 verified bugs in checks: an emptied test, a killed process or a lost verdict reads as green. Merges, runs and verdicts are parsed in several tools with different answers.
**Decision.** A self-test without its tally is refused. Each required job has a named decision. A refusal test names its reason. One reader each for merges, runs and verdicts. The replay of a home's download behaves as Home Assistant does, and comes first, because other groups prove themselves on it.
**Alternatives.** Back-filling about 950 old refusal sites: refused on cost; only sites a diff touches are emptied in turn.
**Consequences.** Some checks that are green today go red on their first run. Gate seconds are measured against R13-OWNER-CI-TIME.
**Serves** S15, S16.

## ADR-R13-016: one owner for each fact, compared by a test

**Context.** Eighteen facts stand in two places. Three differ today: the next sensor, the lowest wood price, the what-if's limits. One has a reader and no writer.
**Decision.** Python owns; card, services and texts read the published value or are compared by the test that #5063 began. Each fact has an owner or a check in PLAN.json (`one_source`). Numbers from outside go through one typed door, and a check refuses a new hand-written one.
**Alternatives.** Publishing every constant as an attribute: the state has a size limit. A shared name wherever two values are equal: refused, a name is added only for one fact.
**Consequences.** The comparing test fails when either side moves.
**Serves** S13, S15.

## ADR-R13-017: release cuts and policy

**Context.** The owner set three minor releases a round, hotfixes at once and a major release at the end, and asks whether trial versions would help.
**Decision.** Three cuts: v12.1, v12.2, v12.3, then v13.0. Recommended: a beta channel with at most ten trial versions, each from a green main, on for this round only, because three groups migrate stores and one moves every plan. Without it, the three minor releases carry the same content. The severity text, the corrected planning workflow and the stand-in rules land as policy pull requests for the owner's review.
**Alternatives.** A trial version per merge: it only asks for updates. No channel: the first home to run a store migration is then everybody's.
**Consequences.** `stamp.py` ignores trial versions today; that is the work of R13-BETA-CHANNEL. Ruled yes on 1 January.
**Serves** S9, S16.

## ADR-R13-018: text follows behaviour, verification last

**Context.** 576 of 953 findings are sentences. Correcting them before the code moves means correcting them twice. The objective puts groups that remove verified bugs (rank 1) before those that do not (rank 2).
**Decision.** Each product group corrects the sentences it makes false. The rest waits for the last product group, except the text of tools and of the development record, which no product group touches. One last check of every surface follows, by parallel readers. A rank-2 group stands before a rank-1 group only where the later one needs its result; every such pair is listed in PLAN.json (`objective.edges`) under this record.
**Alternatives.** Six verification groups: one is enough when it reads in parallel. Text first: refused, by the owner's rule of 23 December.
**Consequences.** The last four steps (text, verification, close-out, release) are serial and take about four days of the schedule.
**Serves** S13, S16.

## ADR-R13-019: a valve without a thermostat is controlled, with a warning where it does not open by itself

**Context.** The approved design of room control writes to thermostats, which hold a room's wanted temperature on their own. A valve without one stays where it was put: closed, when the link, the battery or Home Assistant fails. The design left such valves out. The owner ruled on 1 January that they are built in round 13, and that control is allowed also for valves that do not open by themselves, with a very clear warning and disclaimer.
**Decision.** A group of its own, R13-NZONE-BARE-VALVES, with a design note and a review before its fixer. A test at setup closes the valve, falls silent, and watches whether it opens. The result chooses the text, not whether control is allowed. Where the valve stays shut, or was not tested, the person reads and accepts a warning for that valve before control can be switched on, and the warning stays visible afterwards. It says what can happen: Home Assistant stops, the battery or the radio dies, or the integration is removed; the valve stays where it was, the room may go cold, and the water flow past the pump may fall too low.
**What the note answers with measurements.** Whether such valves can be opened in time before a planned stop, a restart and a removal. How long one may stay shut before it is opened or its command renewed, so that a crash at any hour finds few of them shut, and what that costs in battery and comfort. How many circuits must stay open for the pump's minimum flow, with a silent valve counted as shut. Who holds the room's temperature between two cycles of 30 minutes. That a house without the feature is unchanged, byte for byte.
**Alternatives.** Control only for valves that open by themselves: this was the plan's first form, overruled. A list of makes in place of the test: a list ages, and settings differ between two valves of one make. Leaving all of them out: overruled.
The writer refuses a valve without a stored acceptance; the form that stores it is R13-NZONE-BARE-FORM, after the control and after the room form.
**Consequences.** After a crash nothing of ours can open a valve, so for some valves a cold room is an accepted risk, named to the person and not solved. The acceptance is stored per valve; another valve in its place asks again. The text stands in six languages and is the same in the form, on the card and in the documentation.
**Serves** S3, S8, S17.
