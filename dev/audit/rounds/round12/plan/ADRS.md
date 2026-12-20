# Round 12 plan: architecture decision records (pre-finder draft)

Each record gives the context, the decision, the alternatives, the consequences and the
scenarios it serves (PLAN.md step 2, by scenario id). A record marked "approved shape" is
the approved design of the groups it names (`architect-planner.md` step 5): `designer.md`
is not dispatched for them. Groups marked "designer owed" in PLAN.md get the designer, and
their record here states only the constraints the design must meet. Every record is
conditional on its findings re-verifying at the R12 baseline `<BASE>`. A record whose
findings all close as NOT-REPRODUCED is withdrawn at the re-cut.

## ADR-R12-001: drift owns every instant (approved shape: R12-SEAM-kernel-time)

- Context: #4711, #4712, #4703 and #4569 do zoned differences, decode persisted instants
  and compare naive with aware times outside `drift.py`'s helpers. #4497 lets
  `OverflowError` escape drift's parsers.
- Decision: every elapsed-time, shift, decode and comparison goes through `drift`'s
  existing helpers (`stored_instant`, `comparable_ts` and the UTC helpers). The parsers
  bound representable-but-huge input. No new helper is added where one exists.
- Alternatives: a local fix at each site, refused because the next site repeats the
  defect (class P7, roll-up #4767). A new time module, refused because `drift` already
  owns the concern.
- Consequences: R12-SEAM-store waits on this group (an `after` edge), because the store's
  ahead-of-clock bound (#4481) reads `stored_instant`.
- Scenarios: S-D1-c, S-D7-b.

## ADR-R12-002: InputReader is the one age gate and EntryConfig the one option parser (approved shape: R12-SEAM-inputs-freshness, -inputs-guards, -entry-config)

- Context: live values are aged outside InputReader (#4563, #4490, #4488, #4493) or not
  aged at all (#4491, #4495). An unavailable source is replaced by an invented value
  (#4492, #4446, #4487). Stored options are re-parsed by raw `float()` (#4710) or by the
  coordinator's ten inline readers (#4689).
- Decision: every live read passes InputReader's age and on-change limits. An
  unavailable source is reported missing, the cycle's existing missing-input path runs,
  and the cycle invents nothing. Every stored option is read through `EntryConfig`.
- Alternatives: a per-source freshness gate, refused because the gate would have two
  owners again. Keeping the 5 degC fallback behind a repair, refused because the plan
  would still run on a value that was never measured.
- Consequences: the config groups wait on R12-SEAM-entry-config. `coord_footprint`
  should fall, because the inline readers leave the coordinator.
- Scenarios: S-D1-a, S-D8-a, S-D7-c.

## ADR-R12-003: a load admits a record whole or refuses it loudly (approved shape: R12-SEAM-store)

- Context: #4480 raises at load on a missing indexed key. #4496 saves a default over the
  record when the read fails. #4483 and #4486 drop data with no log line. #4481 and #4482
  admit instants ahead of the clock.
- Decision: `store.DOMAINS` stays the one schema (round 11's ADR-004 line). A record
  missing a key the schema indexes is quarantined, and the domain loads empty. A read
  failure never writes. Each scrub logs once per load.
- Alternatives: default-filling a missing key, refused because the reader cannot tell a
  real zero from a filled one (N-silent-zero).
- Scenarios: S-D1-b.

## ADR-R12-004: the configured plant decides which features are on (approved shape: R12-SEAM-plant-shape)

- Context: a saved setting fails to turn its own feature on (#4445, #4433, #4431). A
  feature runs on a plant that lacks it (#4588, #4585).
- Decision: `topology` and `thermal_model` keep one predicate per feature (round 11's
  ADR-008 line). A saved answer turns its feature on through that predicate, and an
  advisor lists only what the predicate admits.
- Scenarios: S-D12-a, S-D17-b.

## ADR-R12-005: one admission predicate per learner, events booked where they happened (approved shape: R12-SEAM-learners-admission, -learners-dhw)

- Context: a setpoint override (#4698) and a hybrid-owned tank (#4697) bypass
  `learning_freeze`. Charges and draws are booked to the wrong event (#4669, #4587, #4647,
  #4434). A thermostat override is lost on reload (#4457), and an armed experiment is lost
  on restart (#4456).
- Decision: `learning_freeze` is the one predicate on which interval a learner takes (it
  stays round 11's ADR-008). Every DHW event is attributed in `heat_energy` or
  `dhw_learning` before any learner folds it.
- Scenarios: S-D2-c, S-D12-b.

## ADR-R12-006: the ledger owns settlement (approved shape: R12-SEAM-money-settlement, -money-scenario-hybrid)

- Context: a two-owner seam (PLAN.md step 1). The coordinator books settled intervals
  (#4662, #4664) and computes plan spend four times (#4707). `figure_currency` callers omit
  the adopted currency (#4559).
- Decision: the ledger books every settled interval piecewise, at its own prices, fee
  and month. The coordinator hands it the interval and publishes the ledger's figure.
  Plan spend and the savings percentage each have one implementation. Scenario and hybrid
  rules are read from their owners once.
- Alternatives: fixing each booking in place in the coordinator, refused because it
  keeps two owners.
- Consequences: `coord_footprint` and `dup_pairs` should fall. The group waits on
  R12-SEAM-money-tariff, because piecewise booking reads the fee owner's piecewise edge
  (#4665).
- Scenarios: S-D0-c, S-D7-a.

## ADR-R12-007: what is published is what was solved; modes own their floors; the cycle owns timing (approved shape: R12-SEAM-solver-publish, -solver-dhw-legs, -modes, -cycle)

- Context: published rows and labels differ from the solve (#4661, #4660, #4657, #4362,
  #4441, #4361). A both step's legs are decided by float noise (#4401). Away and economy
  floors cross (#4430, #4438). A what-if pair reads two snapshots (#4479).
- Decision: every published plan figure is read from the solve's own arrays. `duty_legs`
  owns a both step's split. Each mode owns one floor, and the comfort band composes the
  floors without restating them. Each solve reads one context snapshot.
- Scenarios: S-D0-b, S-D17-a, S-D1-d.

## ADR-R12-008: a write is landed only when it is read back (approved shape: R12-SEAM-actuation-release, -actuation-lifecycle, -actuation-step)

- Context: restore and release count a call to an unavailable entity as landed (#4400).
  `heat_curve.publish` answers True on a failed send (#4406). The W3 latch never releases
  (#4407). Holds are not handed back (#4398, #4399). The unload restore races an armed
  write (#4478). A step's writes land late or in the wrong step (#4408, #4410, #4411).
- Decision: a write is landed when its entity reads back the value, and not before. A
  release hands back every hold the plan no longer asks for, including the hold of a
  cycle that failed in its reads. Unload restores only after every armed write in flight
  has landed or failed. The prework branches for #4400, #4406 and #4407 (READY) are taken
  in that order, because they share `heat_curve.py` and `off_restore.py`.
- Alternatives: a retry count with no read-back, refused because it repeats the
  unverified-write class (roll-up #4744).
- Scenarios: S-D16-b, S-D1-b.

## ADR-R12-009: test-oracle data lives in the tests (approved shape: R12-SEAM-dead-state)

- Context: #4674 found production symbols that only the suite reads, and two dead
  name-kept members.
- Decision: the suite reads the owner's own structure (`_MENU_NODES`,
  `__init__.PLATFORM_LIST`). The test-only views are removed. Nothing the product reaches
  is removed. The fixer lists, per symbol, its production reads at the baseline (0) and
  the suite reads it moves.
- Risk: `dead_by_reachability` and `public_unused` fall by the removed count. Review
  checks the removal against `fix-review.md` step 14 (metric-gamed).

## ADR-R12-010: a flow step writes only what it rendered; a source is tested before it is stored (approved shape: R12-SEAM-config-flow-input, -config-validation)

- Context: class N12-flow-discards-input (roll-up #4748): Continue setup, DSO re-apply,
  Quick setup and Pre-fill overwrite answers (#4447, #4440, #4442, #4435). Sources are
  stored untested (#4463, #4465).
- Decision: a step's save merges only the keys it rendered into the stored options, and
  each value goes through `EntryConfig` (ADR-R12-002). A source is tested by the same
  reader the cycle uses before the flow stores it. The prework branch for #4463 (READY,
  26 files) is the start, and its footprint is re-measured at `<BASE>`.
- Scenarios: S-D4-b, S-D10-b.

## ADR-R12-011: entity metadata states the entity; log or raise, never both (approved shape: R12-SEAM-entity-metadata, -services-repairs, -blueprints)

- Decision: device class, state class, ENUM options, entity category and icons follow
  the HA rules for the published value. Display names are unique per entry. A handler
  either logs and returns, or raises. Blueprints are tested against the behaviour their
  pages state.
- Scenarios: S-D10-a, S-D8-b.

## ADR-R12-012: the card reads at the owner's units and paints from tokens (approved shape: R12-SEAM-card-data, -card-visual)

- Decision: every value the card shows or writes carries the owner's unit and grid.
  Every colour and size comes from the card's tokens, at 3:1 or better for non-text
  contrast. Hot-file order on the card file is behind round 11's
  R11-OWNER-SETUP-PROCESS-VIEW if round 11's closeout carries that group.
- Scenarios: S-D4-a.

## ADR-R12-013: a barrier recognises every spelling of its rule, each with a planted positive (approved shape: R12-SEAM-test-barriers)

- Decision: each barrier finding adds one planted positive per spelling the finding
  names, beside the existing null control. The two new barriers (#4557, #4550) are
  entries in `tests/entities.py` with the same shape.
- Scenarios: S-D3-b, S-D14-a.

## ADR-R12-014: a sighted counter re-records with its reason; a raise is the owner's (approved shape: R12-SEAM-structure-counters)

- Context: eight `tests/structure.py` counters miss spellings (#4672, #4673, #4676,
  #4677, #4683, #4684, #4685, #4577). Fixing a counter so that it sees more raises the
  measured count.
- Decision: each counter fix re-records its row with the reason in the commit message.
  Where the measured value rises past its budget, the raise waits for the owner's
  confirmation before the branch is pushed (CLAUDE.md rule 2). The current mandate's
  budget-raise path applies only once no paying move exists. Hot-file order:
  R12-RATCHET-LOCAL-ROWS first, because it changes how `tests/structure.py` judges a row.
- Consequences: the holdout `structure` comparison for the round reads the fork with the
  fork's instrument (`plan_audit.py snapshot --instrument <BASE>`), so a sighted counter
  cannot read as a round regression. The plan declares `--allow structure:<metric>` per
  re-recorded metric at the stamp.

## ADR-R12-015: no path lands a pull request on main without a green gate and an approving review at its head (approved shape: R12-GOV-merge-integrity, -scan-coverage, -supply-chain)

- Context: #4645 (critical): the ruleset-toggle admin merge landed red-gate and unreviewed
  pull requests. #4596 and #4597: verdict and approval provenance. #4595: CODEOWNERS
  gaps. #4646: mandate grants.
- Decision: the admin-merge instrument refuses a head without a green required gate and
  an approving review at that exact head. Prework #4645 (READY) is first in the IN lane at
  round 12's start. The owner's standing rulings on admin merges (deadlocks and CI
  instruments only, 2026-12-03, and the CI-starvation path, 2026-12-16) keep their scope.
  This record narrows the instrument, not the rulings. CODEOWNERS, the approval gates and
  workflow files merge on the owner's approving review.
- Alternatives: a policy sentence with no instrument change, refused because the
  defect is in the instrument.
- Scenarios: S-D11-a, S-D11-b.

## ADR-R12-016: one live control per documented refusal; a record shape a policy states is checked by a script (approved shape: R12-GOV-selftest-seat, -selftest-policy, -ci-hazards, -record-contracts)

- Decision: each refusal an instrument documents gets a self-test row that drives that
  refusal live and asserts its exit, and a null row. These are light carries (owner
  ruling 2026-11-13 on carry limits by kind). The arch-score gate's control (#4620) sits
  beside `gate.py`. `score.py`, `vector.py`, the weights and the calibration are not
  edited (`architect-planner.md` step 6).
- Scenarios: S-D11-b, S-D13-a.

## ADR-R12-017: each mandate is stated once (approved shape: R12-GOV-policy-dedup)

- Decision: each mandate stays in the file that owns it, and every other file cites
  that file. This is policy, so each change merges on the owner's approving review, and
  the honest description of a change that alters what a seat must do is "policy".
- Scenarios: S-D11-c.

## ADR-R12-018: text after behaviour (approved shape: every R12-TEXT group)

- Context: round 11's ADR-010. A text group that lands before the behaviour it
  describes is re-opened.
- Decision: every R12-TEXT group carries `after` edges to the behaviour groups that change
  the text it states. On a file a text group shares with a behaviour group, the text
  group goes later in the hot-file order, even where the projection starts it earlier.
  Round 11's R11-DOCS-TRUTH-DELTA carries, if carried, go before R12-TEXT-docs-setup and
  -docs-mechanics.
- Scenarios: S-D5-a.

## ADR-R12-019: instrument findings in the intake register are built at round 12's start (recommendation, pending owner confirmation)

- Context: round 11's plan deferred its D11, D13 and tooling D14 findings to the round-end
  proposal triage under the instrument freeze (card P11). The owner's ruling of 2026-12-19
  says every r12-intake issue is "closed with the number, or its fix planned". The freeze
  lets proposals ACCEPTed at a round's end be built at the next round's start.
- Decision (recommended): the eight instrument and governance groups (R12-GOV-*), plus
  R12-TEXT-comments-tooling and R12-TEXT-dev-docs, are built in the window where the
  freeze admits instrument work, round 12's start, beside the six ACCEPT groups. Any
  group not started when the R12 judge register lands goes to round 12's round-end triage
  as a proposal.
- Alternative: round 11's precedent (defer all of them to the round-end triage). It
  conflicts with "its fix planned" for 93 issues (the sum of those ten groups' issue lists
  in PLAN.json), and it leaves #4645 (critical) open for a round.
- Status: pending owner confirmation. It changes how the freeze reads for register
  findings.

## ADR-R12-020: a prework branch is a starting point, not a fix

- Decision: a READY branch (15 of 34) is its issue's group's first commit series. The
  fixer rebases it onto `<BASE>`, re-runs the issue's harness at both ends, and owns the
  pull request (`fixer.md` steps 2-8 re-execute after the rebase). A branch with no
  PREWORK.md at its tip (16) is read as an unreviewed delta. Its fixer may take it or
  discard it, and says which in the body. The three BLOCKED branches (#4402, #4403, #4404)
  carry measured evidence into R12-SEAM-actuation-feedback's design and no code.
- Counts: `git ls-tree` of each `origin/prework/r12/<n>` and the first line of its
  PREWORK.md, read 2026-12-20 (`build/pwfiles.sh` logic in PLAN.md step 3).

## ADR-R12-021: the scorer is not edited in the round it measures (defers #4675, #4678 to #4682)

- Context: six D7 findings are blind spots in `tools/audit/archscore` counters. Fixing
  them edits the scorer, which `architect-planner.md` step 6 forbids P3 to plan, and it
  would change the instrument that reads this round's end-to-end dS.
- Decision: defer, with an owner card owed, to after round 12's end-to-end reading.
  The card offers building them as the first group after the R12 stamp, so the next
  round's fork is read by the corrected scorer.

## ADR-R12-022: the six round-11 ACCEPT groups do not gate the finders

- Context: the owner ruled on 2026-12-19 (about 14:45Z) that R12-INSTR-REF-PRIVACY-ATTRIB,
  R12-INSTR-PREPR-SIMPLIFY, R12-CI-STRESS-SCOPE, R12-RATCHET-LOCAL-ROWS,
  R12-INSTR-OWED-LINES and R12-DESIGN-REVIEW-READINESS have `gates_finders` false, and that
  they are built at round 12's start.
- Decision: they enter the draft roster in lane IN with `gates_finders: false`, rank 2
  in the objective (no register finding), and no `after` edge. Their roster `severity` is
  `medium`. No register severity exists for them, and `medium` is the value 82 of round 11's
  117 IN-lane groups carry on `handoff/audit-r11-roster`. Shared-file contact is
  hot-file order. R12-RATCHET-LOCAL-ROWS goes before R12-SEAM-structure-counters
  (`tests/structure.py`). R12-CI-STRESS-SCOPE goes before R12-SEAM-test-gates
  (`tests/stress.py`). R12-INSTR-OWED-LINES goes before R12-DESIGN-REVIEW-READINESS
  (`bus.sh`), and before R12-GOV-record-contracts if #4604's fix lands in `postmerge.py`.
  R12-INSTR-REF-PRIVACY-ATTRIB goes before R12-GOV-scan-coverage (`ref_privacy.py`).
  R12-GOV-merge-integrity goes before R12-DESIGN-REVIEW-READINESS (`merge_train.py`).
