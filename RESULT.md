INCOMPLETE
R13-SEAM-ENTITIES, live review. Newest head e745b7323d, from main 33fe6194ce, whose custom_components are those of 4989674191, the base of every run. Most runs were made at 9c4d8447c6, one at 59ff7fc910; since 9c4d8447c6 one README row, the argument of waiting() and four lines of tests changed. The fixer has not frozen a head, so this is no verdict. Nothing blocking is open in what is built.
12 findings sent while it was being built: 9 blocking and 3 notes, all corrected before a freeze and each checked by a run of my own. See FOUND.tsv.

## How
- Read: every changed line of custom_components, twice, with the callers and readers of what it changes, to the pump, the store, the entity and the card.
- seam_entities_live.py puts a house in a real Home Assistant 2026.12.0 with its own registries and stores, walks it through 12 situations (set up, solved, settled, everything turned on, Off, 3 h Off, 3 h Comfort, 3 h Boost, Economy, Auto, 3 h of failed solves, no prices) and lays base against head: entity id, unique id, name key, class, unit, state class, options, category, enabled, features, attributes, availability, log lines, pump calls.
- seam_card_live.mjs draws the card from the same states.

## Base against head, by house
- Every thermometer and hot water; debug collection; valve read, written or set by hand; two floors; two slabs; one store; rooms; heat curve by topic: the differences below and no other. The house that writes its valve makes the same 8 writes.
- Wood: the two wood entities are unavailable too with an old plan. Sun and tariffs: Solar Surplus unavailable; Monthly Peak's projected peak, Power Headroom's hours ahead and the export price on the space plan gone with the old plan.
- Second source with a valve: Second Heat Source Status says "standby", not "active", with an old plan, without the old hours and costs; the same block on the space plan follows. An automation that runs the source on "active" stops with the plan.
- No indoor sensor, no hot water, duty sensor: only the hidden reason is new. Heat curve by number: the same two pump calls in another order, once.
- Never different in any house set up anew: entity id, unique id, name key, class, unit, state class, options, category, enabled, features, log lines. History, statistics and dashboards keep their entities.

## What differs, and why
1. Plan older than its limit (Off, Comfort, Boost, failed solves), and from a start until the first plan: baseline cost, predicted savings, savings percentage, hot water cost, hot water schedule, schedule, schedule steps, insight, narrative and, where present, predicted room, wood pair, solar surplus are unavailable. Before, they showed the old plan (#5141).
2. The two Plan sensors say "no plan", slots empty, totals null; the house's settings stay; active_now follows the live action.
3. Six attributes of the climate entity are null then: hot water cost, savings, savings percentage, pre-heat urgency, solar and wind factor.
4. Input Problem has waiting_for, each unavailable entity with its reason (#5130). Last Optimization has plan_stale and plan_stale_limit_minutes, which the card reads (#5400).
5. Observed COP: modelled_cop is null without an outdoor temperature, no longer the one of 5 degrees (#5125).
6. DHW Schedule says "no schedule" where it said "0 heating periods" (#5126). On a flat day no step is called cheap (#5127).
7. ECL110 Effective Displace is empty without a topic and shows with a state topic alone (#5129).
8. DHW Temperature's dhw_required_temperature follows the window of now when no plan is in force.
- The live action, its power and setpoint, also with an old plan, and every call to the pump are the same at both ends.

## Update, restart, failed first refresh
- Update from v12.0.0 with the registry filled, six houses: no entity new, gone or renamed, no registry event, pump call or log line; a second start moves nothing.
- Inputs added in Options before the update: the 12 entities off for want of them are turned on, with one more set-up (#5128); added in the running house 17. Entities a person turned off stay off, and all do where "Enable newly added entities" is off for the entry.
- Started again after three days in Off, five houses: no value of the old plan left.
- Failed first refresh, three houses, new and after an update: the entry retries, then the same 84 entities and the same pump calls. With a valve set by hand 16 are unavailable until the first plan, 6 before, then 4 and 4.

## The finders' harnesses, base to head
- Entity gate 9 left off and 7 of 20 verdicts to 0 and 0; invented COP 24 to 0; zero periods 1 to 0; flat price 45 and 54 to 0 and 0; displace 2 to 0; expired plan 576 to 0 of 960 publications; matrix, enabled but dead without a reason, 29 to 0.
- Still counted by the matrix, and not this group's findings: eight opt-in sensors off by default (D8-s3-77), DHW Heavy Day without hot water (D8-s3-75), the matrix not yet a test (D8-s3-79).
- Two cannot judge the head, explained: m4_defaults (9 to 9, its registry model never runs the turning on; in the real registry 12 to 0) and m8_card (7 to 16, its states lack the limit the card now reads; the card drawn from real states is right). m9_worth calls an argument that is gone.

## Own mutants, against the branch's 17 checks
- 22 killed, one of them by an error and not by a check; each of the six small fixes has a check of its own. Kept by other tests: three by the fixtures (the solar surplus now by a check too), one by entities.py. No effect in a running house: two.
- Two survive the branch's own section: in_force stripping only an old plan, not "no plan yet"; a payload gate that opens on False. The two together turn six fixtures of golden.py stale.
- Mutation ledger 0 refused; the six coordinator fixtures change as claimed and nothing else; budgets only go down.

## Notes, not sent
- sensor.py:958, docstring of ScheduleSensor: "the state, the attributes and the entity all stay exactly as shipped", but the entity is now unavailable with an old plan.
- At the start of each solve Input Problem's attributes change once more (Optimize Now waits); they already change on every update. Without any price Input Problem is unavailable itself, as before, and shows no reason.
Docs: README.md:507, an entity is turned on when you add its input, does not hold where "Enable newly added entities" is off. The release note in the body names the new and the unavailable sensors, but not that Second Heat Source Status goes to "standby" with an old plan, where an automation may run the source on "active".
Left: the fixer's freeze and the verdict; the one-zone valve house (over my time limit at both ends); whole suites at the newest head.
