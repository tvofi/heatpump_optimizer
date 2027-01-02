# The owner's standing rulings

Purpose (the orchestrator's wording, confirmed by tvofi on 2026-11-15: "This is
exactly how I see it"): this file is a holding area below policy, not a second
rulebook. (1) An entry policy already states is dropped. (2) An entry that should
bind every session permanently graduates into policy, or into a decision record
when it is structural and its reasoning must be kept, and then leaves this file.
(3) What remains is operational or temporary: the current mandate,
round-specific direction, and preferences too fine-grained for policy. (4) The
file should stay small and shrink over time; a growing file is a signal that
rulings are not being promoted.

Every ruling of tvofi's still in force, with its date. Quoted text is his words
verbatim, typos kept; "as recorded" marks a ruling whose words were not kept,
and "orchestrator's reading" marks an interpretation, never his. A ruling given
to an orchestrator lands here in its next pull request; one superseded moves to
the closing list, naming its successor. An entry belongs here only while no
policy file states it (tvofi, 2026-11-15: "Also screen the rulings for overlap
with policy, if both policy and rulings mandates something, policy is the right
place"; "The point with this is that policy files and policy related files
should follow good data integrity practice, no duplication, that creats risks of
divergence"). Re-read on change after every compaction
(`dev/governance/roles/orchestrator.md` section 0).

## Authority and the mandate

- **Current mandate:** comment 8291310856 on #3394, scope all, until
  2027-01-31T23:00Z: "MANDATE: agents may approve as tvofi, scope all, from
  2027-01-01T21:26Z until 2027-01-31T23:00Z". 2027-01-01: "Extend the mandate
  as you suggest in the canonical form."
  Cite it in every approval posted as tvofi; ask him for an extension at the
  time, never assume one (2026-11-14: "I will extend the mandate when needed").
- 2026-11-08: "it can still be done by you under the mandate. The mandate means
  you may act as me in any way necessary without asking?" The orchestrator posts
  that review itself and never sends it back to him (what such a review must
  carry is decision 0013's).
- 2026-11-15: "The owners own words can also be you under the mandate." Wording
  the owner owns (dimension briefs) may be written under the mandate, declared
  with its id.
- 2026-10-25: "You can toggle a ruleset under the mandate as you have done
  multiple times before." Narrow it, restore it, read it back, log it.
- 2026-11-13: "Remember you have GitHub admin rights under the mandate."
  2026-11-09: "Yes delete it, you are free to make that call under the mandate"
  (removing a stuck CI run that holds the programme).
- 2026-11-13, card X1: "No, mandate stays as is" (actuator-write pull requests
  stay approvable under it).
- 2027-01-01, on statements and confirmations made in his name: "you have a
  valid scope all approval to act as me" (orchestrator's reading: such a
  statement is made under the mandate and is not put to him).

## Decisions put to him

- 2026-11-15: "For any decisions, if i don't answer within 5 minutes, go with
  what you recommend and log it".
- 2026-11-15: "Dont default to bring me cards when I have not been active the
  last hour. When I am active, try the 5 minute wait first. Not cards that pause
  your turn".
- 2026-11-13: "Describe all the audits findings and han anything to me as
  decision cards before applying", for audit findings he asks to see (narrowed
  by the 2026-11-15 card rule above).
- 2026-11-07: "Remember to not act on anything before I have decided on the
  verified findings though" (verified is not decided).
- 2026-11-12: "It has already been decided that that should be dropped." Read a
  group's roster stage and note before asking; a settled ruling is not re-asked.
- 2026-10-21 (as recorded): seat questions are decided by the orchestrator under
  the mandate, never surfaced to him in a seat's final text.
- 2026-11-15: "Send judgement-heavy rulings to a seat for a recommendation first
  (an Opus reviewer, or Fable when it is truly architectural), then decide. The
  contract already asks for this on architectural calls." (the orchestrator's
  proposal, accepted in these words; `orchestrator.md` section 5's architect
  note covers concurrent fixes only, so the whole rule stays here).
- 2026-11-15: "Raise effort for a single turn when a ruling warrants it, not for
  the session.".
- 2026-10-29: "there is never a scenario where I would not want to" (fix every
  slip found; never ask).
- 2026-11-12: "Stop replying to no-op notifications to be a bit more token
  effective."
- 2026-11-14: "If they never use it, ship them without it" (cloud seats are
  created with no connectors; never repeat the connector notice).

## Round scope and the objective

- 2026-11-15: "As soon as everything that is critical to land before the finder
  phase, the finding phase can start in parallel with the remaining groups";
  "Only the finder critical are required for finder start"; "i meant cutover as
  when the finders are finished, so that such groups can move in parallel with
  the finders." What is still open when the finders finish goes to the architect
  and planner phase. "Token Ledger not critical to land before finders."
- 2026-11-13: "Make sure the future rounds can use the audit playbook even with
  the addition of the objective function and the improved audit dimension. It
  should also make the round orchestrator pick up the carries and pre-finder
  carries from the previous round."

## The instrument freeze, proposals and root cause

- 2026-11-13: "This should be the shape for instrument fixes, prototype
  local fixes in-round, file proposal permanent fixes for consolidation and
  cost/benefit that is carried to the start of next round". (The freeze's
  exceptions, local in-round fix and round-end triage are `orchestrator.md`
  section 5's and `proposal-triage.md`'s.)
- 2026-11-01: "On any deadlock, you fix it by hand while waiting on the
  permanent fix." 2026-11-13: "For the relay, this repos shape is fix it
  locally, file permanent fix as a proposal".
- 2026-11-14, loop-study cards: "L1 loop ledger: Yes · L2 countermeasure order:
  Yes · L3 unread not red: Yes · L4 price induced work: Yes · L5 triage by
  instrument: Yes · L6 probation revert first: All three parts · L9 generate
  after merge: Yes · Build timing: At round 11 start, per the freeze" (L7 and
  L8 are `defect-root-cause.md`'s; see Superseded). Build timing: before the round ends
  (`orchestrator.md` section 5).
- 2026-09-16: "deploy the rca, it should be done immediately and not deferred as
  owed" (product and release defects and outages; tooling friction is counted by
  family and analysed at round end, L8). The trigger and the separate seat are
  `CLAUDE.md`'s and `defect-root-cause.md`'s.
- 2026-11-13: "you may have a fixer have more carries based on their kind,
  locally for now and filed as a permanent proposal" (operational until the
  round-end proposal triage rules PC-1113-08).

## Priority, caps and the critical path

- 2026-11-09: "Your absolute, critical top priority is to never let the critical
  path or outside PRs slip, ever."; "This should under no circumstances never,
  ever be allowed to slip since it is outside request"; "These types of
  worksrounds is definitely warranted for landing critical path an outside
  request PRs as well."
- 2026-11-07: "all accepted outside issues or contributions should be
  prioritized higher than audit or owner submitted ones unless i call the owner
  one a hotfix".
- 2026-10-28 (as recorded): a hotfix is a production bug the owner or a user
  reports, a feature he calls a hotfix, a critical bug found while fixing, a red
  required check on main, or a machinery bug deadlocking all merges. 2026-10-29:
  "critical-path PRs jump the record step too" (card, 2026-11-15: "Keep both
  parts").
- 2026-11-11: "Do it, it is already decided and should be built in, no critical
  path, outside or hotfix PR should wait in CI queue"; "Dont do A" (no merging
  on a combined proof with the required-check rule narrowed).
- 2026-11-08: "every item must always have someone on it" for every open pull
  request, ready handoff and unblocked group (as recorded).
- 2026-10-28: "no pr should wait without reason, in particular not CP prs";
  2026-10-18: "act on work waiting on you, you should never ignore it";
  2026-11-06: "Anything ”owed” means by definition you should act in the same
  round"; 2026-11-14: "Act on everything that is owed in the same turn always".
- 2026-11-08: "Raise the coordinator cap to 3" (ordering by owning seam, not
  shared file, is `orchestrator.md` section 5's).
- 2026-11-05: "The point with the roster and plan is to avoid such file
  conflicts" (compare open pull requests' files before queueing).
- 2026-10-25 (as recorded): new work goes to an existing open group; a new group
  only when nothing is in common.
- 2026-11-07: "The dependsncy is backwards, user docs verify need to be after
  every user facing change. Verify no other seams are backwards".
- 2026-11-01: "Each time the plan html is updated, compare the real state
  against the gantt, mechanically if possible, and have slips surfaced to you to
  act on, defer or accept."
- 2026-10-30: "dark mode should absolutely not be scoped out. you have your
  mandate". User-visible quality is never scoped out for cost or ownership.

## Merges, CI and reds

- When a merge train is run, it runs in batch mode with combined proof and with
  overlap, and it pauses while a stamp runs: 2026-11-01: "batch mode should be
  the default mode but the merge seats keep dropping that info"; 2026-11-07: "I
  meant the batch mode with combined proof that the train supports"; 2026-10-22:
  "It is recommended to run the train with --overlap as long as ci of the prs
  are run"; 2026-10-24: "have the merge seat run with batch where possible, and
  always overlap"; 2026-11-08: "The train should pause while a stamp is running
  the next time." These bind nothing while merges are single (card, 2026-11-15:
  "Keep, scoped to train runs (Recommended)").
- 2026-11-04: "keep records such as triage and roster edits on separate
  branches, and merge them with main only around the stamp and in batches";
  "records should not drown out production PRs. Merge the record PRs together
  with stamps". 2026-11-15, card "Hold delivery rows for the stamp too": the
  automatic delivery-rows pull request (record/autofix) also waits and merges
  with the stamp batch, never on its own guard between stamps. 2026-10-28: "we
  should keep them, but that kind of reviews are for sonnet seats" (record pull
  request reviews).
- 2026-11-04: "DONT CLOSE THEM. JUST CANCEL THEIR CI RUNS".
- 2026-11-04: "You don't have to pause merges due to CI ratchets red, since it
  was not caused by any PR".
- 2026-10-28 (as recorded): cancel superseded runs every sweep, CP and hotfix
  heads included ("keep cancelling them, yes"); never a live head or main.
  2026-11-13: "2. Yes" (cancelling superseded main runs while Actions is
  healthy); 2026-11-11 (as recorded): never while Actions is degraded.
- 2026-10-21: "A pr still needs valid evidence" (fix an over-firing check's
  classification, never the requirement).
- 2026-11-04 (as recorded): a heavy pre-PR script runs once per code; a fixer's
  run is not repeated at the opening (scoped prepr is `fixer.md` step 5's).
- 2026-11-11: "4. Go with what you recommend" (a finished merge verdict may post
  before CI is green; the train still gates CI).

## Reviews

- 2026-12-23 (as recorded): he approved the #4838 exemption: a
  `class-ratchet-red` block does not count toward the three-round rule.
- 2026-10-04: "in general, blocked review verdicts go back to the original
  fixer."
- 2026-11-11: "the reviewer has to be fable under the reviewer >= fixer model
  rule" (a reviewer's model is at least the strongest author's; orchestrator's
  reading since 2026-11-15: a Fable reviewer only where the reviewed work is
  itself of that class).
- 2026-11-07: "Remember that a significant new feature should have a design and
  design reviews, especially outside ones. Post on the outside PR that the
  feature is being planned with the design choices made, then post again with a
  link to the plan html as soon as the public page has landed" (whatever its
  size; design first for L and XL is `orchestrator.md` section 5's).

## Outside contributions

- 2026-11-06: "the plan html for an ongoing round should be made publically
  available from a suitable place in the developer documentation on the repo.
  [...] When the plan html is done, and any outside submission is on the roster,
  the plan HTML should be linked in an answer to the outside submission." (Each
  outside submission's disposition is `orchestrator.md` section 5's.)
- Fallback, for an outside pull request decision 0017 does not admit (order by
  card, 2026-11-15: "I3 first, I2 as fallback (Recommended)"): 2026-11-06:
  "R10-PR-CONTRACT-OUTSIDE should be cancelled, drop that path"; "With our
  additions in mind, change the strategy to mergeing our version, but thank the
  outside cotributor in the PR description".

## Seats and models

- 2026-12-25: "Yes, please be econoical with your machine use"; "Also remember to
  use sonnec and haiku seats where enough, use opus where it is needed"; "make
  sure the model routing is persistent". Orchestrator's reading: haiku runs
  tests and reports them; sonnet does work with a clear spec and a check
  (repairs a reviewer spelled out, text, records, tooling); opus does design,
  solver, physics, control, reviews, audits, judging and a repair sonnet failed
  twice. A machine starts only when its result can change a named decision;
  tests a merge requires are never cut.
- 2026-12-23: "to keep your context from compacting to often, you might offload
  handling the merges to a standing merge seat and dispatches to a dispatch seat
  (only if needed and helpful)." Reading: the owner suggests, optionally, a
  standing merge seat for merges and a dispatch seat for dispatches, to limit
  context compaction; it is not a requirement.
- 2026-09-17: "the orchestrator should route to sonnet and haiku models where
  reasonable"; 2026-09-24: "only start your opus 5.5 fixers with medium effort".
- 2026-11-15: "From now on, reserve fable for the most complex, architectural
  work, both for fixers, finders and reviewers". 2026-11-11: "S and M groups may
  go to Opus when no oracle exists or if the groups requires judgement";
  2026-11-12: "Budget is fine for important work".
- 2026-10-25: "the triage seat should be opus, since it requires judgement";
  2026-11-15: "product-feature triage can run on opus".
- 2026-10-21: "try to keep heavy runs on cloud runners to keep the box load
  under control"; 2026-10-25: "dont forget cloud seats are uncapped" (where a
  fixer runs is `orchestrator.md` section 5's).
- 2026-11-08: "Don't forget that you have a cap of 7 local seat that you can use
  for fixers and reviewers as well, best used for work that might need
  sendmessage communication"; "Repeated failures of cloud seats on the same
  prompt could warrant running it on a local seat instead that has sendmessage."
- 2026-11-11: "When you re-fire any seats, have them pick up from the work the
  previous seat left"; "when you schedule seats, you can schedule them in just a
  couple of minutes".
- 2026-10-21: "I get these notifications to approve the cloud seats, there is a
  documented dispatch that uses scheduled tasks, use that".
- 2026-11-04 (as recorded): cloud seats get generous windows, and their liveness
  and output are checked every sweep.
- 2026-10-22: "You are free to restart seats or start entirely new seats as you
  see fit"; 2026-11-01: "You would not need my go ahead for something like
  that."
- 2026-11-09: "Drop it, the seats should use cheaper sub seats when the frugal
  guard says so"; 2026-10-21: "The frugal guard should be on but it should allow
  you to read the policy that binds you". No seat edits `.claude/settings.json`.
- 2026-11-04 (as recorded): every local seat type can message the orchestrator.

## Record, handover and identity

- 2026-11-14: "The resume prompt is generated mechanically".
- 2026-10-28: "sweep should also include the record beat"; "mechanically replan
  and generate the plan html". 2026-11-08: "I would like the public plan page to
  refresh on every update to it without needing a stamp"; "Have a cheap seat
  read it next time".
- 2026-11-13: "5. Leave." (duplicate record lines on #3394 stay).
- 2026-09-24 (as recorded): the owner is named only "tvofi" (card, 2026-11-15:
  "Keep the naming rule only"; who approves what is `CLAUDE.md`'s Identity).
- 2026-11-12: "ok, correct any references to that script or remove it entirely"
  (`nudge.md`, which binds Cursor orchestrators only).
- 2026-10-28: "no, you keep working while waiting on background jobs";
  2026-11-07: "NEVER run long scripts inline. Daemonize or background, or use a
  seat".
- 2026-11-01: "Fix this and dont let it slip again" (the wake loop is re-armed
  after every exit and compaction).
- After a compaction, check running seat briefs and pending steps against the
  instrument pages that changed (card, 2026-11-15: "Retire K11, K12 on parity
  (Recommended)").
- 2026-11-09: "Yes, keep the local one, but propose an update to the live one to
  cover the gaps". The local liveness hook is retired once the tracked hook is
  installed and shown to cover it (same card).

## Releases

- 2026-11-01: "to not stall the programme when waiting for ci on main when you
  stamp, admin stamp to keep the merges flowing with overlap"; 2026-11-12: "You
  may stamp without waiting for main"; 2026-11-08: "Stamp manually without
  waiting for main." (When `--allow-red` may be used is `orchestrator.md`
  section 11's.)
- 2026-11-09: "You should have at least one new feature in custom_components or
  3-5 bug fix PRs touching that path between the stamps, if I don't tell you
  otherwise". (Orchestrator's reading: the releases ruling of 2026-12-31, under
  Round 13 rulings, narrows this on what lies between stamps.)

## Round 12 readiness rulings, 2026-12-22

- 2026-12-22 (as recorded), P835 and P837 graduation: staged shadow-first
  graduation approved (P835 early `ci-red` return after 20-dispatch shadow;
  P837 carry-shadow routing after 1-week shadow; file-disjointness carry
  remains refused). Implemented in PR 2.
- 2026-12-25 (correction of the record, not a ruling): "Implemented in PR 2" above
  holds for the P837 shadow row alone. The P835 watcher was recorded as built and is
  not in the tree: at `771c3df737` nothing under `tools/audit/seat/` returns a review
  early on an owed red.

## Round 12 rulings, 2026-12-23 to 2026-12-25

Text in parentheses before or after a quote says what it answers or binds.

- 2026-12-25: "Do not defer work to round 13, even if it means delaying round
  closure. That is always the rule. But try to optimize the plan first"
- 2026-12-24: "I mean that a feature should never negatively affect any type of
  setup in the combination matrix of heat system installs. This is always the
  rule, for every feature (it is the generality dimension of the audit
  programme)"
- 2026-12-25: "When you do optimizations like this, be sure that the solutions
  is simple, general and doesn't create unnecessary complexity by special case
  handling, aligned with the audit generality dimension, the objective function
  and the architecture dimension" (moves to policy with CLASS-CLOSE-GOV).
- 2026-12-25: "Call all test scripts what they are actually named"
- 2026-12-25: "Archives of past work history should not be classified as dead"
- 2026-12-25, on hung cloud test seats: "Stop them, you may always do that when
  you need."
- 2026-12-24: "Remember that the planner architect can plan refactorings and
  deduplications that are not related to bug fixes, the judge will have to take
  that into account." (`architect-planner.md` step 6 states refactor groups
  only where findings fall short of the target, and `judge.md` states neither.)
- 2026-12-25: "Please make sure the playbook is stateless and applicable on any
  future round"
- 2026-12-25: "It is key that bankaifans install remains at least as good as
  today, since it is the one known live installation. Under the generality rule
  it should also work for any combination of a common combi tank setup and other
  piping and heat pumps."
- 2026-12-25: "Is there such a thing as mixed combi tanks on the market? If there
  is, i suggestion an option to setup whether you have a separated or mixed
  combi tank. If you set separated, it behaves similarly or the same as two
  tanks but is visualized correctly in the process flow tab."
- 2026-12-25: "Agreed, and also ask whether it is a tank in tank, which would
  behave like a tank with no difference between too and bottom (assumption)"
- 2026-12-23: "Make sure to plan any docs and texts fixes in an optimal way
  during the round, since some of our planned groups might change the behaviour
  the docs describe."
- 2026-12-25: "Also, you have many seats ongoing (not a problem per se), please
  make sure their tasks are not overlapping or redundant"
  (orchestrator's reading: before a job is published its files and its question
  are compared with every live and queued job; a shared question gets one owner,
  named in both texts).
- 2026-12-25 (`R12-OWNER-NIGHT-MINIMUM`): "If the planner allows the same colder
  temperature today at night for everyone and that is intended, make that offset
  configurable."
- 2026-12-25 (`R12-OWNER-NIGHT-MINIMUM`): "This depends on your settings. ...
  It should only behave that way if configured that way"
- 2026-12-25, answers to seven numbered questions: "1. Yes. 2. Yes. 3. Yes, it
  can also suggest figures based on sensor data, if possible and truly helpful.
  4. Yes, in those conditions. 5. Go by your recommendation. 6. Yes. 7. Show me
  the list first." What they decide, by number: (1) the assistant's first step
  (a set-up check in the house and a page of outcomes, no model) is built this
  round, in a new group `R12-OWNER-ASSISTANT-GUIDE`; (2) the program may read
  its own sensors' history once a week, inside the house; (3) the assistant may
  also suggest figures from sensor data where possible and truly helpful;
  (4) trying values for price against comfort only if the ten-house test and the
  time on a small computer hold; (5) tank in tank ships as an option once the
  combi design is approved; (6) the policy texts of `R12-CLASS-CLOSE-GOV`
  (simplicity, model routing), the round playbook and the merge method may merge
  after an approving review without tvofi reading them first, under mandate
  7995383668; (7) dead documents: the list first, nothing deleted before.
- 2026-12-25 (`R12-OWNER-ASSISTANT-GUIDE`): "Have the AI do things where it is
  truly helpful. Anything that can be made mechanically should be mechanical. I
  would, however, want it to be able to point out likely misconfigurations, such
  as setting a heat pump return temperature as a floor loop return temperature
  on an install when these temperatures would not be the same, if possible."
- 2026-12-26 (`R12-OWNER-ASSISTANT-GUIDE`), asked whether the AI pre-filling of
  the 11 answers in the first set-up goes too: "Yes, remove it."; and: "But it
  also means that the simple checks have to be built"
- 2026-12-26 (`R12-CLASS-CLOSE-GOV`), asked whether simplification should be an
  audit dimension or be clarified in the architecture dimension: the
  architecture dimension enumerates every special case, threshold and exception,
  each owing a general reason and a measured benefit, and the generality
  dimension guards every simplification over the setup matrix: "Yes."
- 2026-12-26 (`R12-CLASS-CLOSE-GOV`), on the generality dimension (every feature
  helps a setup, leaves its plan alone, or is off there with the reason; every
  level, every pair, known real installs, shared stores), asked whether wider or
  narrower, beside the ruling of 2026-12-24 on the combination matrix: "Good.
  Make sure to identify any more known installs, there are multiple users that
  has described their setup and submitted diagnostics files"
- 2026-12-26 (`R12-OWNER-BUG-CAUSE`, `R12-OWNER-FINDER-PAIRS`,
  `R12-OWNER-SETUP-TESTS`): "I want you to add recording the cause of every bug,
  two independent finders per area, and automated tests across all setups (to a
  reasonable/realistic degree)"
- 2026-12-25 (`R12-OWNER-STATELESS-DOCS`, `R12-OWNER-ROUND-PLAYBOOK`; the first
  2 are `web-decomp-stage.js`, and `codeql-triage-poll.sh` with its page): "You
  may delete the first 2. Pictures and logos stay, since they define the
  integrations visual design voice. I agree with moving round 9-11 to the
  archive, I also suggest archiving round documentation as permanent round
  closeout action to be added to the playbook"
- 2026-12-25 (`R12-OWNER-STATELESS-DOCS`): "Yes, I still use antigravity"
- 2026-12-25: "Changed my mind on the cursor rules, they stay. Both antigravity’s
  and cursors general rules should be generated mechanically from the canonical
  Claude rules, and only platform specific details are added by that platform"
- 2026-12-25: "I expect you to file issues on them wired to the group that
  closes them as per the rule" (orchestrator's reading: a fault found in released
  code gets its issue, named under the group that closes it, in the same turn as
  its owner).
- 2026-12-25: "prioritize cloud runs, local runs and ci based on the existing
  priority rules and your sound judgement"
- 2026-12-25, night order renewed: "While I'm away, you make sound decisions
  yourself in my place, based on the recommendations"
- 2026-12-26, on batch D2: "maybe go with the version that works the best for
  the largest number of/most realistic houses and keep an open issue for the
  house that is not optimal?" (orchestrator's reading: D2 ships the best version
  for the realistic houses; a rare house that stays worse is an open issue with
  an owner group; the general rule of 2026-12-24 stands for everything else).

Said in the lead's session on 30 December; where no comment is named, no
second copy was found.

- 2026-12-30 (`#4493`, PR #4855), on a backup-heater, booster, or
  capacity-limited flag that reports only on change reading as stale after
  30 minutes (`#4493` stays closed, nothing owed): "i agree with the 30 min
  limit"
- 2026-12-30 (Plan v47 section 6 answers — (1) reopen 13 issues and 19
  groups from closure audit; (2) `#4658` one honest attempt in O3, ship
  without it and keep open if backtest fails; (3) `#4451` clearer help text
  suffices; (4) `record/*` and `handoff/selftest-absorb` exempt from
  fix-review verdict, approving review stands in, Dependabot not exempt;
  (5) all round 13 branches stay on `origin` above the 4-branch cap;
  (6) keep ruleset switch-off for admin merges this round; (7) if Batch R +
  Combi cannot be split, may merge over size limit alone with two
  reviewers): "1. yes. 2. yes. 3. yes. 4. yes. 5. all round 13 branches
  stay, they go above 4. 6. yes 7. yes, alone and with two reviewers"
- 2026-12-30, `R12-OWNER-ASSISTANT-GUIDE` settled after study (26 December
  design stands: `C1` 11 setup checks first, then `C2`/`C3` remove
  `assistant.py` and `assistant_flow.py` whole; all Round 13 work merging
  only in R13 fix phase; Claude Code briefs new R13 help-page-without-AI and
  AI-test groups): "Yes to all five / Plan the help page and the AI test for
  Round 13, with no AI if it fails"
- 2026-12-30, (who leads after the empty stand-in records, and what stand-in
  tests must be) "offloading github ci bottlenecks with cloud ci or standin
  ci should be allowed, but it should be properly scoped, have a valid
  proof, but follow all independent review and owner review rules"
- 2026-12-30, (five decisions on the root-cause judge's plan: 1. stand-in
  tests count only through GitHub's `gate` and stay off until that is built,
  which replaces the yes of the same day to switching the ruleset off for
  merges (replaced in turn: `orchestrator.md` section 11); 2. the owner makes a login without administration rights and
  withdraws the old one; 3. the groups of that plan may be built in round 13
  in spite of the tool freeze; 4. the policy texts; 5. the exam before
  leading binds Claude sessions too) "yes to all but you approve policy
  acting as me under the scope all mandate"
- 2026-12-30, (both finders of dimension D15 work with the diagnostics of real
  installations) "Keep D15 local / Both D15 finders run as Claude seats
  [...]; nothing goes to Google"
- 2026-12-30, (the round's plan page) "That is not the mechanical html, use
  tracked tools and local overlays, do not handwrite."

## Round 13 rulings, 2026-12-30 and 2026-12-31

Text in parentheses says what an entry binds. The section's entries come from
the lead's session; no second copy.

- 2026-12-31 (`R13-CARD-HOUSE`, the card design "the house", approved): "Card
  looks great and I want it built that way. Minor detail, nothing happens when
  why now is expanded"
- 2026-12-31 (`R13-OWNER-CI-TIME`): "One group I want in round 13, a CI
  optimization group. It should aim for safely reducing the median CI time by
  30-50%, by for example scopeing both which scripts run and which parts of
  scripts run, sharding, ideally dynamic sharding, eliminating waiting time,
  among other improvements. Both github, cloud and standin ci in scope"
- 2026-12-31 (`R13-OWNER-CI-TIME`, dynamic sharding): "What I meant with
  dynamic sharding was that ci rebalances itself by moving shards blocks as test
  script length increases" (orchestrator's reading: a shared list that machines
  take blocks from is dropped; shards are rebalanced from recorded block times).
- 2026-12-31 (`R13-HA-DEPS`; settling a group's carries,
  `dev/governance/rules/finding-propagation.md`; v12.0.0), three questions,
  given here in the orchestrator's wording: 1. whether automatic Home Assistant
  updates wait 24 hours, not 6, and automatic merging may be switched on after a
  trial run the lead has checked; 2. whether dismissed or moved carries settle a
  group only beside at least one implemented one; 3. the exemption of
  `valve_storage_low_target` (+0.124 %) in v12.0.0. The whole answer: "1. Yes.
  2. Yes, but any remaining carries must also be routed to live groups. 3.
  Accept." Of the second half of answer 2 the owner said later "this is not an
  addition, it is existing policy": it is the rule in `finding-propagation.md`.
  Answer 3 was spent with v12.0.0.
- 2026-12-31 (development framework), answers to four cards. To the first, as
  recorded: stay on our own setup and do not move to an outside agent platform.
  To the second: "Yes, in the planned gate" (orchestrator's reading: a claim
  without a recorded test run counts as unverified). To the third: "Run the test
  only" (orchestrator's reading: on noting agent starts in advance; the test
  read 0 % removed, so nothing is built). To the fourth: "Try it now"
  (orchestrator's reading: a fixed script in Claude Code leads about five small
  changes, beside today's way).
- 2026-12-31 (state), answers to four cards. "Yes, with a status field"
  (orchestrator's reading: round, critical path and merged are worked out when
  read). "Yes" (orchestrator's reading: a source that is too old reads unknown,
  and a dead one is repaired or removed). "Yes, in round 13" (orchestrator's
  reading: one record and one writer for each job, message, result and verdict,
  after the merge gate). "Count first" (orchestrator's reading: a database only
  if more than 20 % of new cases would have been prevented by one).
- 2026-12-31 (releases; narrows the entry of 2026-11-09 under Releases on what
  lies between stamps, orchestrator's reading): "Plan for a version bump at each
  round and as today, but try to do only 3 minor bumps within a round. Hotfixes
  always go out immediately. Consider a beta channel with up to 10 releases
  within a round"
- 2026-12-31 (improvement ideas for round 13, answers to the cards, as
  recorded; the cards, by these short names, are `CARDS.json` on
  `probe/pre-t-judge-r13-ideas`): accepted `thermostat`, `safe-if-stopped`,
  `honest-saving`, `phone-messages`, `cold-alarm`, `all-well`, `pause`,
  `still-learning`, `price-sources`, `fewer-entries` (withdrawn
  the same day, see `clear-first-setup` below), `first-hour`,
  `hot-water-by`, `feel-buttons`, `comfort-choice`, `backup-heater`,
  `look-back`, `fewer-notices`, `family-view`, `power-limit`, `plan-calendar`,
  `pump-recipes`, `hot-water-device`; refused `typed-prices`; `calm-releases`
  is answered by the releases entry above; the rest later.
- 2026-12-31 (round 13 finders that returned with cells unreached): "Remember
  coverage should be complete, so you have to cover with more finders or give
  generous time limits"
- 2026-12-31 (seats that run long): "Start long running finders with the two-way
  communication and heartbeat and tell them to run long scripts in the
  background (if possible without timing out) so you can verify the liveness of
  them"; "There is a tracked tool for two way" (orchestrator's reading:
  `seat_comms.sh`, an out-of-tree prototype).
- 2026-12-31 (`clear-first-setup`, in place of the withdrawn `fewer-entries`):
  "I want to revert the decision on the 80 to 15 entities change, but change the
  group to instead be very very clear on first onboarding which settings are
  mandatory and which are not, and be clear about which additional ones helps
  the most. (if it is not clear already, then the group drops altogether)"; and:
  "There is already some functionality like this in the card that might need to
  be aligned with this, so we dont create two sources of truth"
- 2026-12-31 (one source of truth, on four proposals, given here in the
  orchestrator's wording: a rule in `dev/governance/roles/fixer.md` step 17; a
  wider step 8 in `dev/governance/dimensions/D7.md` and step 1 in
  `dev/governance/roles/architect-planner.md`; a test that compares the card
  with the Python code; no new score metric; the three texts are merged,
  22d99927655, #5061): "Agree all 4". 2027-01-02: "I want to promote the one
  source of truth rule to high importance policy, written into every contract it
  applies to" (owed by `R12-CLASS-CLOSE-GOV`).
- 2026-12-31 (the board; adds to the entries on owed work under Priority): "The
  rule is, you should always act on all new board lines, record their
  disposition, in the same turn"; and, on the reading after each compaction:
  "The point with your policy and rulings re-read is to always follow those
  rules"

## Round 13 rulings, 2027-01-01 and 2027-01-02

Text in parentheses says what an entry binds; question texts are the
orchestrator's wording.

### Releases, merges and tests

- 2027-01-01 (releases of round 13): "I want few releases this round".
  2027-01-02: "If there are batches ready that dont belong in a patch release,
  change the release to a minor bomb if they are ready faster than the patch.
  You should hold off merges for no reason" (orchestrator's reading: "should
  not").
- 2027-01-02 (no merge is held until a release, product included; what a stamp
  itself pauses stands): "Why is every merge held until the stamp? If it merges
  cleanly or almost cleanly, it shouldnt affect the stamp much if other PRs are
  merged"; "Reconsider product prs as well."
- 2027-01-02 (a merge on stand-in tests while `gate` cannot read them; until
  2027-01-31): "If not done yet, yes you may use ruleset disable."
- 2027-01-02 (the signed test box of the gate plan is not built; taken up again
  on a day without GitHub runners, or once its full run takes under 76 minutes):
  "Agree."

### Scope of round 13 and of later rounds

- 2027-01-01 (every accepted idea, the card "the house", the full n-zone model
  and the what-if page): "I will decide that all of these features goes in r13";
  asked "Do you approve the plan for round 13?" (`plan/r13` at `e4dd4e526652`):
  "yes, approved"
- 2027-01-01 (direction after round 13; an intention, not yet an order): "I
  think I probably will start round 14 as a pure quality round, continue that
  way in r15 and possible 16 and consider the audit programme "done" by r15 or
  r16 if it has converged enough"
- 2027-01-01 (converged, a preliminary definition; `D14.md`'s stop rule states
  the part on faults: also few faults that the finders probably missed, and the
  architecture target met): "This is a good preliminary definition of
  converged."; on that target: "his target is always 30% in each round but his
  final target is met when architecture is near "perfect" and there is truly no
  more moves that truly improves architecture without gaming the score and he
  has fulfilled the targets in the objective function."
- 2027-01-01 (round 14's finders: a third by simulation where serious faults
  hide, one for text; the plan is a carry of
  `R13-OWNER-PROPOSAL-TRIAGE`): "Yes, add this proposal for round 14"
- 2027-01-02 (tools, while round 13 runs): "Remember that we have a freeze for
  new instrument groups, local overlay and round end proposal if anything comes
  up"; the exception, two module lists that must agree: "Build it now anyway,
  but remember. One source of truth"

### Round 13 groups

- 2026-12-30 (`R13-CARD-HOUSE`, binding beside the approval of 2026-12-31): "I
  don't want it to remove the process flow or the setup boxes on the setup tab(
  it may change thematic details only on these elements) or the planned vs
  actual charts (on the health or advisor tab)"; "Also make sure it is designed
  for the full n-zone model"; "It may move things around and it may change
  colors within the integrations documented design voice"; "keep warm colors
  representing heat in the graphs and the house, but make other elements blue to
  compensate"
- 2027-01-01, answers to fourteen numbered questions on the plan and the what-if
  study: (1) replaced, see the next entry; (2) the two temperature sliders move
  from the Plan tab to the what-if page; (3) 12 to 45 s on a Raspberry Pi 4 with
  a buffer tank; (4) leave out direct control of bare valves; (5) a manual
  change lasts to the room's next day or night boundary, 2 hours at least; (6)
  without a buffer tank, rooms are controlled only once their shares of the flow
  are entered; (7) 7 of 10 good days in shadow before the first write; (8)
  everyone in the home may read the help page; (9) numbers on the card in the
  reader's own language; (10) a price sensor without a unit is asked about once
  in setup; (11) a beta channel, at most ten versions; (12) the architecture
  target's spread rule recorded as not met for round 13; (13) three counters of
  the score that read wrongly are corrected, start and end both read again; (14)
  the severity definitions. "1. Yes. 2. Yes. 3. Yes, as long as it is clearly
  shown it it calculating, but try to aim for below 10 seconds on all installs.
  4. No, build it. 5. Yes. 6. Yes. 7. Yes. 8. Agree. 9. Yes. 10. Yes. 11. Yes.
  12. Accept. 13. Yes. 14. Yes."
- 2027-01-01 (the what-if page and its slider for daytime warmth, which replaces
  answer 1; and `R13-NZONE-BARE-VALVES`): "release the page earlier without that
  slider and add it later. About the bare valves, even if they do not open by
  themselves on homeassistant stop allow control of them, with a very clear
  warning+disclaimer"
- 2027-01-02 (`R13-NZONE-BARE-VALVES`): "you may implement with the clear
  warning, and that no more than 50% of the radiators may be closed until it is
  proven. Other valves may go down to 25%."; "Stricter limits in extreme cold
  weather is ok."; on outdoor limits of +5 C for an unproven open-or-shut valve
  and +2 C for a position valve under 75 %: "The limits are ok"; on reading them
  from the coldest hour of the next 7 days, a shorter forecast counting as cold:
  "Build option B."
- 2027-01-02 (control of rooms; the 7 of 10 days counted as the design review
  proposes): "agree, but the user should be able to override and turn it on
  anyway with a warning"; in very cold weather at most half the rooms are
  lowered at once: "yes, 50% in very cold weather"
- 2027-01-02 (`R13-THERMOSTAT`: a turn of the thermostat without an end lasts
  the rest of the day or night, and the card offers Always): "Thermostat: A."
- 2027-01-01 (`R13-SENSOR-PLACEMENT`, design first): "I would also want a
  placement warning when there is unnatural swings."
- 2027-01-01 (`R13-DAY-RECORD`), asked "Should the day record be deleted when
  the integration is removed?": "Yes."
- 2027-01-01 (`R13-SEAM-SPEED`: kinds of house over 60 s on a Raspberry Pi 4 may
  stay so with their plans unchanged, each listed with its time, a limit that
  may only go down): "go with that"; and for all solve-speed work, every round:
  "The long term goal for all solve speed work should still be below 60s on all
  houses"
- 2027-01-02 (`R13-COMFORT-MONEY`), asked whether the update may convert a
  comfort weight a person has set by hand in homes that do not use kronor, so
  that it means the same as before, said first in the release note, and whether
  the exchange rate to the krona is the right yardstick: "yes to both"
- 2027-01-02, asked whether the line that weakens the pull towards a raised day
  temperature may be changed now that it is measured (`R13-SEAM-OBJECTIVE`;
  narrows the answer of 2026-12-30 on #4451), and whether the hot-water tank
  comes under the cold alarm below 40 degrees, as a group of its own: "yes to
  both. You may decide in my place under the mandate"
- 2027-01-02, on the lead's list of 43 decisions of the night before, which
  stand in their groups' designs and pull requests: agreed, every one but the
  limits of the bare valves (above). Among them: no shared database, and the
  loop-cost limit at 0.2675.

### Issues from findings

- 2027-01-01: "I suggest we file all the bug classes found by the finders as
  issues and each unique finding as sub issues."; "Also sort the already opened
  issues this way" (orchestrator's reading: open issues that state a fault). Low
  documentation and wording findings go into checklists by class and area
  instead: "Agreed". 2026-12-31: "Remember that issues are filed on findings
  that survive after the judge."

### Machines, seats and tokens

- 2027-01-01 (the normal way of working): "It is still wise to be as token
  efficiency as you can, that always applies"; "you may still route work to opus
  where it is really needed, such as complex or architectural work. Normal
  effort as standard. Sonnet and haiku where feasible"; "mainly use the servers
  for mechanical compute with cheap seats". 2027-01-02: "you may use as many
  cloud seats as you need in normal operations, just in the normal token
  optimized way"
- 2027-01-01 (work ahead of its turn): "Some speculative work with very low
  re-work risk on the critical path are allowed even in normal operations"; on a
  group such as the house card: "It might, if it can cleanly be stacked on top
  of the work that is ongoing on the critical path, as a normal way of batch
  building"
- 2027-01-01, on findings of a review going to the fixer as they are found, "so
  the fixers can correct it immediately" (orchestrator's reading: do it,
  measured per group).
- 2027-01-02 (until 2027-01-06T00:00Z): "Keep the groups flowing, critical path
  prio one. Always keep the servers saturated why they live."; "Try to balance
  your work so that your tokens just runs out on Wednesday 01:00 at the latest,
  and take help from antigravity as much as possible."; "Regularly check the
  burn rate against the plan and adjust up and down as needed"
- 2027-01-02 (Antigravity; narrows "Antigravity only builds" and the rule that
  every reviewer runs on Opus): "As long as antigravity's work is acceptable,
  you may use it unlimited with maximum throughput."; "it might be wise to have
  antigravity handle most work on the servers, where it is capable enough";
  "Antigravity also has reviewers it can use on simpler branches"
  (orchestrator's reading: simpler is tests, tools, development documents,
  comments and plain texts; pump control, solver, learners, stores, card
  behaviour, merge gates and policy stay with Claude reviewers).
- 2027-01-01 (the token study; rule texts for the helper limit, test receipts
  and routine jobs are drafted for approval before round 14, a carry of
  `R13-OWNER-PROPOSAL-TRIAGE`): "1. Yes. 2. Yes. 3 yes"; "It should clearly not
  increase the likelihood of orchestration slips"
- 2027-01-01 (the re-read check): "Fix all the gaps, now. Always in the same
  turn"
- 2027-01-02, decided by the orchestrator on the recommendation after no answer,
  not a ruling of tvofi, who can change it: P835 dropped, and record/autofix
  waiting for each release.

## Superseded, spent or expired

Entries retired up to 2027-01-02 are in
`dev/archive/rulings-spent-2026-12.md`; a later one is listed here.
