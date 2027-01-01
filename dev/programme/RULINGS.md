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

- **Current mandate:** comment 7995383668 on #3394, scope all, until
  2027-01-15T06:14Z: "MANDATE: agents may approve as tvofi, scope all, from
  2026-12-23T13:25Z until 2027-01-15T06:14Z". 2026-12-23: "I can not post a
  comment manually. You have admin rights as tvofi. Post it now verbatim"; the
  orchestrator posted the agreed text on that order.
  Cite it in every approval posted as tvofi; ask him for an extension at the
  time, never assume one (2026-11-14: "I will extend the mandate when needed").
- 2026-11-08: "it can still be done by you under the mandate. The mandate means
  you may act as me in any way necessary without asking?" The orchestrator posts
  that review itself and never sends it back to him (what such a review must
  carry is decision 0013's).
- A seat's denial is never laundered through the mandate (the raise-under-mandate
  rule moved to `CLAUDE.md` rule 2 and decision 0013; see Superseded).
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

- 2026-11-13: "Also verify that the other dimensions also covers the full
  codebase in their contracts, I want future rounds to always check everything
  in their dimension, not only small samples" (for D5 and D6, `D6.md` states it). Where `D3.md` and `D11.md`
  still sample, the change is owned by R11-PRE-BRIEFS-TEXT part 2.
- 2026-11-15: "As soon as everything that is critical to land before the finder
  phase, the finding phase can start in parallel with the remaining groups";
  "Only the finder critical are required for finder start"; "i meant cutover as
  when the finders are finished, so that such groups can move in parallel with
  the finders." What is still open when the finders finish goes to the architect
  and planner phase. "Token Ledger not critical to land before finders."
- 2026-11-15: "Remember that any still open round 10 groups need to be moved to
  round 11 before or at cutover, round 10 no longer is active".
- 2026-11-13: "Make sure the future rounds can use the audit playbook even with
  the addition of the objective function and the improved audit dimension. It
  should also make the round orchestrator pick up the carries and pre-finder
  carries from the previous round."
- 2026-12-31 (what a round's finders cover): "All finders, in every round,
  should always cover the full universe of that dimension. Rerunning on old
  ground can find new bugs"

## Round 11 plan, design and ratchet rulings, 2026-11-18

Words not kept are marked "as recorded"; the bracketed readings are the
orchestrator's.

- 2026-11-18, the P3 plan (as recorded; mandate 6893738184, after one hour
  without an answer): (1) floor metrics count as the third scored class, with
  the 40% cap checked at stamp; (2) the instrument-comment deferral to round 12
  is confirmed (tooling freeze); (3) the ADR-007 designer starts in the first
  wave; (4) the circ term is banked only with a registered restore owner and a
  no-circ case added; (5) the architect's small fixes apply without a fourth
  review (designs owed for R11-SEAM-tests and R11-SEAM-card, the dead-state to
  ratchets edge dropped, the hub brief's stale-holder check). Confirmed by him
  the same day: "I confirm your plan".
- 2026-11-18 (as recorded), `R11-ARCH-OBJECTIVE` carry 390ea33c: the settlement
  rows stay UNDECIDED in the 0018 record, with no policy change.
- 2026-11-18 (as recorded), D3 in round 11: the late-intake D3-s1 finding or
  findings go through verifier and judge into the register, and the remainder
  runs on cloud boxes, with results to the plan as an addendum and deviation. The
  late finding was judged by one seat acting as verifier and judge, a recorded
  deviation; an independent re-judge is owed at plan review, then a plan
  amendment.

## The instrument freeze, proposals and root cause

- 2026-11-13: "This should be the shape for instrument fixes, prototype
  local fixes in-round, file proposal permanent fixes for consolidation and
  cost/benefit that is carried to the start of next round". (The freeze's
  exceptions, local in-round fix and round-end triage are `orchestrator.md`
  section 5's and `proposal-triage.md`'s. When accepted proposals are built:
  the ruling of 2026-12-26 below, triaged and built before the round ends.)
- 2026-12-23: "from now on, round 12 has an instrument freeze. All non production
  code changes that is already in the plan stays, but any new ones not in the
  plan is fixed with a local overlay and a round end proposal is filed." Reading:
  in round 12, instrument changes already in the plan proceed; a new instrument
  change not in the plan is made as a local overlay, and a round-end proposal is
  filed for it.
- 2026-11-01: "On any deadlock, you fix it by hand while waiting on the
  permanent fix." 2026-11-13: "For the relay, this repos shape is fix it
  locally, file permanent fix as a proposal".
- 2026-11-14: "limiter first, write that in" (R11-PRE-MACHINERY-LIMITER before
  the other pre-finder instrument groups).
- 2026-11-14, loop-study cards: "L1 loop ledger: Yes · L2 countermeasure order:
  Yes · L3 unread not red: Yes · L4 price induced work: Yes · L5 triage by
  instrument: Yes · L6 probation revert first: All three parts · L9 generate
  after merge: Yes · Build timing: At round 11 start, per the freeze" (L7 and
  L8 are `defect-root-cause.md`'s; see Superseded). Build timing: see the ruling of
  2026-12-26, before the round ends.
- 2026-09-16: "deploy the rca, it should be done immediately and not deferred as
  owed" (product and release defects and outages; tooling friction is counted by
  family and analysed at round end, L8). The trigger and the separate seat are
  `CLAUDE.md`'s and `defect-root-cause.md`'s.
- 2026-11-13: "you may have a fixer have more carries based on their kind,
  locally for now and filed as a permanent proposal" (operational until the
  round-end proposal triage rules PC-1113-08).
- 2026-11-01: never propose or triage CI-capacity widening: runners, paid plan,
  second account (as recorded). 2026-11-13: "No" to raising the Actions
  concurrency limit; never ask again. 2026-11-12: "You know you can run seats
  locally if needed right?" (a macOS-only check runs on a local seat).

## Process changes ruled 2026-11-13 and 2026-11-14

- Cards, verbatim: "P1: Yes · P2: Declining cap, one in one out, severity route
  narrowed · P3: Yes · P4: Yes, local and cloud · P5: Keep and do the rest · P6:
  Yes · P7: Yes, fold in · P8: Yes · P9: Yes, design first in round 11 · P10:
  Yes · P12: Yes, during round 11 · P13: Yes · P14: Yes · R1: Yes, keep one
  exception seat · R2: Yes, render on change · R3: "Full for CLAUDE.md,
  orchestrator contract and rulings; changes only for instrument pages" · X1:
  No, mandate stays as is · X2: Yes, trial" (P11 is `orchestrator.md` section
  5's; see Superseded). On P9, P10, P12, P14, R1, R2: "They should be fixed in
  the beginning of round 11 before the finders run".
- 2026-11-14: "Day 1 plus shadow" (the shadow runs beside round 11 as a
  measurement; the switch to an integration branch is his decision after it);
  "Yes." to "small shadow first; driver only if the replay passes"; "If cloud
  seats for speculative gating is feasible, they should run haiku";
  "remerge_main.sh definitely needs to be scoped down aggressively" (merging
  main only on a conflict is `fixer.md` step 6's).
- 2026-11-14: "Keep them open" (never close a re-routed pull request to cut the
  branch count).
- 2026-11-11, study review: "I agree with all the recommendations" (as recorded:
  `tests / ci-ratchet` advisory on a push to main; D11 and D13 name the
  convergence scorecard). 2026-11-12: "2. Round 11" (the product-only required
  check set).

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
- 2026-11-13: "All production groups now goes above the cap" (orchestrator's
  context: the soft cap of 20 open pull requests before starting new groups,
  2026-11-11). Narrowed by the next two entries.
- 2026-12-23 (from a verbatim copy noted at 09:21Z): "You have 42 open PRs,
  way above the soft cap of 20, that means you cannot start work on new
  unblocked groups except critical path, outside and owner groups. Have an
  opus seat design a merge drain strategy, including merge order, batching
  with the merge train, stacking and admin merges with ruleset disable for
  instrument only errors. Target should be to drain the open PRs within 4
  hours".
- 2026-12-23: "Critical path, outside and owner groups are never on hold, they
  go above the cap".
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
- 2026-12-23, about #4780 alone: "If 4780 genuinely was verifiable green, you
  may admin merge it with ruleset disable".
- 2026-12-23 (as recorded): cloud tests stand in for GitHub at every step,
  review start, mint, posting the signed verdict, approval and merge, when
  GitHub's own run is missing or was cancelled; a GitHub check that concluded
  failure still needs a named cause.
- 2026-12-23 (as recorded): wave 1's product group may land before its
  calculation-count results, and a minor speed regression is fixed in a
  follow-up pull request.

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
- 2026-11-06, for every outside pull request either way: "For outside PRs, the
  reviewer needs to take extra care on code security".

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
- 2026-10-22: "please have your seats not post claude code footers, especially
  not with direct links to sessions".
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
- 2026-11-13: "Every release requiring extra steps should either be shipped with
  an automated migration script or very clearly describe the human action needed
  at the beginning of the release notes."; "the incorrect config flow text and
  the release notes omission are defects in themselves".

## Round 12 readiness rulings, 2026-12-22

Words not kept are marked "as recorded". Rulings 1-4 below were recorded from
tvofi at `2026-12-22T01:26Z` for `R12-DESIGN-REVIEW-READINESS` (design r3
`4f281710fdc67ab6955f682228f8e12f40150be7`):

- 2026-12-22 (as recorded), `head_ready.py` row `inherited-named`: auto-waive
  in-tree at `review` and `verdict`, keeping `train` and `merge` refusing
  (`(NOT_READY, "red-inherited")`) and preserving precedence for any unnamed
  inherited red, `unread` red, `pending` checks, or `approval`. Implemented in
  PR 2.
- 2026-12-22 (as recorded), `ciproxy` `PASS` receipt survival across
  `ci: re-record closures`: fail-closed diff-scope-unchanged (`selected(head) ⊆
  selected(anc)` and `MODE: FULL` did not appear anew, via
  `review_carry.py --mode ciproxy`). Implemented in PR 2.
- 2026-12-22 (as recorded), P835 and P837 graduation: staged shadow-first
  graduation approved (P835 early `ci-red` return after 20-dispatch shadow;
  P837 carry-shadow routing after 1-week shadow; file-disjointness carry
  remains refused). Implemented in PR 2.
- 2026-12-25 (correction of the record, not a ruling): "Implemented in PR 2" above
  holds for the P837 shadow row alone. The P835 watcher was recorded as built and is
  not in the tree: at `771c3df737` nothing under `tools/audit/seat/` returns a review
  early on an owed red.
- 2026-12-22 (as recorded), `probe/ci-*` trust/signing identity: dedicated
  `$HPO_IDENTITY_DIR/identity-ciproxy.pem` slot (fail-closed in code when
  absent; listed in `tools/audit/seat/owner_only.py` `IDENTITY_FILES`), reusing
  existing `identity-approver.pem` key material locally once PR 2 lands.
  Implemented in PR 2.
- Note on `.github/CODEOWNERS`: PR 1 of `R12-DESIGN-REVIEW-READINESS` touches
  three code-owned paths (`dev/governance/roles/fixer.md`,
  `tools/audit/carry_audit.py`, and `.claude/workflows/web-fix-wave.js`), which
  require `@tvofi` approving review under `main-protect` code-owner review.
- 2026-12-22, as recorded (round 12 plan, "Target spread rule: option (c)"; ADR-R12-042): the 40% cap on one metric's share of the round's dS stays recorded as unmet; no weight is edited; a round-end proposal (`proposal-triage.md`) re-weighs the scored metrics.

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
- 2026-12-25: "Can you make sure to cleanup the tree to maximum 4 branches"
- 2026-12-25: "At round end, same as last round"
- 2026-12-25: "Archives of past work history should not be classified as dead"
- 2026-12-25: "Also look for dead documents that should be cleaned up"
  (answered by the later ruling below on the first 2).
- 2026-12-25, on hung cloud test seats: "Stop them, you may always do that when
  you need."
- 2026-12-24: "Remember that the planner architect can plan refactorings and
  deduplications that are not related to bug fixes, the judge will have to take
  that into account." (`architect-planner.md` step 6 states refactor groups
  only where findings fall short of the target, and `judge.md` states neither.)
- 2026-12-25, on making the designs of round 13's per-room zones now, with the
  building left in round 13: "Yes, do as you recommend"
- 2026-12-25, on the loop-call budget raise of v11.1.1: "Yes it is ok provided
  the slow machine update fixes it"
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
- 2026-12-24, on the architecture-score study: "Change of plan. I want the
  architecture score study done as soon as possible"
- 2026-12-25, on the setup assistant: "No, hold that off for a while. I want an
  investigation of the AI assistant functionality, so that it makes full use of
  all useful available data to enable the user to set an optimal configuration
  for their install, in general, absolutely not only tied to combi tanks"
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
- 2026-12-25: "the general rule from now on should be that the AI should only do
  things no reasonably simple mechanical check can do"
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
- 2026-12-26 (`R12-CLASS-CLOSE-GOV`), to six clarifications (D15 replays every
  known real install as configured, D9 compares with the previous release, D0
  runs days off the forecast, D2 tests money scaling and odd prices, D8 judges a
  reading by its role, test houses take the program's configuration path): "Yes"
- 2026-12-26 (`R12-OWNER-INSTALL-REPLAY`, `R12-OWNER-RELEASE-SPEED`,
  `R12-OWNER-PROPOSAL-TRIAGE`): "These tools go in during the tool freeze. Also,
  I like the round end proposals to be triaged and instrument group(s) for what
  makes the cut for the next round done before round end"
- 2026-12-26 (`R12-OWNER-PROPOSAL-BUILD`), asked whether the approved tool groups
  are also built before the round ends, not only planned: "Yes"
- 2026-12-26 (`R12-OWNER-BUG-CAUSE`, `R12-OWNER-FINDER-PAIRS`,
  `R12-OWNER-SETUP-TESTS`): "I want you to add recording the cause of every bug,
  two independent finders per area, and automated tests across all setups (to a
  reasonable/realistic degree)"
- 2026-12-25, on the button that asks the model for tuning proposals: "Yes,
  remove the button once the setup check replaces it"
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
- 2026-12-30 (Plan v48 — one-time exception to the 2026-12-25 no-deferral
  ruling: G1, G2, Batch R + Combi, L1, S0, W, Z, and the final organic
  green FULL run stay in round 12; O1–O3, P1, P2, C1–C3, T-A, T-B,
  V1–V4, K, and N move to round 13's fix phase, keeping unfinished stages
  with next step and the owner's words via `roster_edit.py`, not `done`,
  not `deferred`, 0 stranded carries; running-house defects are not
  covered by the move): "Move all of it / Optimizer rest, assistant
  removal, texts and tooling move; v12.0.0 around 2 January"
- 2026-12-30, `R12-OWNER-ASSISTANT-GUIDE` (Round 13 work; `C1` 11 setup
  checks + removing AI tuning-proposal button and AI pre-filling proceed as
  designed; deletion of the whole assistant stops pending a Round 13 study
  on diagnostics analysis and troubleshooting): "Do as designed, but instead
  of removing it, study how it can be made truly helpful, like analysing
  diagnostics data and help troubleshooting"
- 2026-12-30, `R12-OWNER-ASSISTANT-GUIDE` settled after study (26 December
  design stands: `C1` 11 setup checks first, then `C2`/`C3` remove
  `assistant.py` and `assistant_flow.py` whole; all Round 13 work merging
  only in R13 fix phase; Claude Code briefs new R13 help-page-without-AI and
  AI-test groups): "Yes to all five / Plan the help page and the AI test for
  Round 13, with no AI if it fails"
- 2026-12-30, Round 12 closeout lead handoff (Claude Code leads Round 12
  closeout: merges, reviews, PRs, roster, records, and tagging; Antigravity
  builds, fixes, runs quick local tests, and pushes `handoff/*` refs only):
  "Take over the lead / I merge, review, keep records and tag; Antigravity
  only builds and fixes"
- 2026-12-30, (two design defects of `R12-CLASS-CLOSE-PRODUCT`, rows 14 and
  53, that is the pump starting by itself in a planned pause on flow
  set-point installations, and two checks that judge missed hot water
  differently: designed during round 13's finder phase, built first in its
  fix phase) "shall the two design defects (the pump starting during a
  planned pause, and the two checks on missed hot water) move to Round 13?
  yes"
- 2026-12-30, (who leads after the empty stand-in records, and what stand-in
  tests must be) "offloading github ci bottlenecks with cloud ci or standin
  ci should be allowed, but it should be properly scoped, have a valid
  proof, but follow all independent review and owner review rules"
- 2026-12-30, (five decisions on the root-cause judge's plan: 1. stand-in
  tests count only through GitHub's `gate` and stay off until that is built,
  which replaces the yes of the same day to switching the ruleset off for
  merges; 2. the owner makes a login without administration rights and
  withdraws the old one; 3. the groups of that plan may be built in round 13
  in spite of the tool freeze; 4. the policy texts; 5. the exam before
  leading binds Claude sessions too) "yes to all but you approve policy
  acting as me under the scope all mandate"
- 2026-12-30, (replaces decision 1 above: stand-in and cloud tests may carry
  a merge until the new gate is built, the lead verifying each time that
  every relevant check was completed; and work of round 12 may move to round
  13 so that round 13 starts early) "Changed my mind, stand-in and cloud ci
  might still run until the new gate is built, but you verify all relevand
  checks were completed before merge. I still want round 13 to start as
  early as feasible, defferals allowed"
- 2026-12-30, (both finders of dimension D15 work with the diagnostics of real
  installations) "Keep D15 local / Both D15 finders run as Claude seats
  [...]; nothing goes to Google"
- 2026-12-30, (the round's plan page) "That is not the mechanical html, use
  tracked tools and local overlays, do not handwrite."

## Round 13 rulings, 2026-12-30 and 2026-12-31

Text in parentheses says what an entry binds. The section's entries come from
the lead's session; no second copy.

- 2026-12-30 (every session): "run long scripts in the background so you stay
  responsive"
- 2026-12-30 (every session): "Make sure everything you and antigravity does
  makes optimal use of prompt cache and has optimal token use"
- 2026-12-30 (which seats may run before the finders): "Do not dispatch finders
  for round 13 yet, only fixers and designers and their reviewers." Replaced by
  the next entry once its conditions hold.
- 2026-12-31 (start of round 13's finders), asked "May I start the finders as
  soon as that's the case, without asking you again?", answered "Yes". The case,
  in the orchestrator's wording: the evaluation reviewed, ruled and merged; the
  full-coverage rule on `main`;
  the three Home Assistant dependency changes on `main`; the baseline pinned
  with architecture score and scopes check.
- 2026-12-30 (`R13-ARCHITECT-PLAN`, `R13-CARD-HOUSE`,
  `R13-PROCESS-VIEW-LOOSE-PIPE`, `R13-NZONE-FULL-MODEL`): "Yes, the card may go
  to design review. Only one small thing, the process view has a pipe that leads
  to nowhere. Up to the fixer to solve. The fix for this, including the other
  R13 planned items (including the full N-zone model implementation) will go to
  the R13 architect planner, to plan optimally together with the finders issues
  and his architecture score and objective function convergence goals."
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
- 2026-12-31 (serious bugs that are open before round 13's plan, asked whether
  small, contained fixes may merge before it): "You decide case by case based
  on whether it is likely to cause much rework or not after the architect has
  planned his architecture and objective function work"
- 2026-12-31 (the second finder of each pair in round 13; orchestrator's
  reading: it does not end the ruling of 2026-12-30 that both D15 finders run as
  Claude seats and nothing goes to Google): "You use as many of
  antigravity's finders as the allowance allow (I think it should almost cover
  it), then you backfill with a mix of fable 5.2 and opus 5.5 depending on area,
  to make the last pairs with your normal opus 5.6 finders"
- 2026-12-31 (improvement ideas, round 13 only): "For this round I want three
  opus seats look at the full integration holistically from a usefulness/user
  experience perspective, then propose at least 15 improvements each, then a
  judge deduplicates, consolidates and rank the ideas, which comes to me as
  decision cards, any that I accept goes to the architect planner to plan the
  implementation."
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
  with the Python code; no new score metric; all three changes still to be merged):
  "Agree all 4"
- 2026-12-31 (the board; adds to the entries on owed work under Priority): "The
  rule is, you should always act on all new board lines, record their
  disposition, in the same turn"; and, on the reading after each compaction:
  "The point with your policy and rulings re-read is to always follow those
  rules"

## Superseded, spent or expired

Entries retired up to 2026-12-26 are in
`dev/archive/rulings-spent-2026-12.md`; a later one is listed here.

- 2026-12-24, the architecture-score study at the end of round 12, before the
  round 13 baseline: superseded the same day by "Change of plan. I want the
  architecture score study done as soon as possible".
- 2026-12-25, "Yes, remove the Cursor copy of the rules": superseded the same
  day by "Changed my mind on the cursor rules, they stay".
- 2026-12-30, Round 12 tandem finish (Antigravity leads building, merging,
  roster edits, records, and stamping; Claude Code runs one of the two Batch
  R + Combi Opus reviews, holds the `'accepted'` gate on closing R12
  groups/issues/closeout/stamp, verifies S0 and Batch W, runs heavy tests on
  its 28 cloud seats, and takes over Batch R + Combi if two review rounds
  request code changes): "Split it that way, but consider taking over the
  big batch if it fails multiple review rounds. Your cloud capacity is 28
  seats by the way. I can have antigravity fire up its own cloud as well if
  helpful" Superseded the same day by "Take over the lead".
- 2026-12-30, the three decisions for the close of round 12 (the `stress.py`
  exception, what "Fully green" means, release before branch clean-up; #3394,
  comment 8241494719), "yes to all three": spent with v12.0.0.
- 2026-12-30, (Batch R + Combi is part of v12.0.0; the deferrals allowed the
  same day do not cover it) "The big batch stays in round 12 so v12 earns
  its version bump. It should land efficiently and optimally" Spent with v12.0.0.
- 2026-12-30, (who builds Batch R + Combi after its second review) "Dont take
  the batch over if it truly would cost a day." Spent with v12.0.0.
- 2026-12-31, the card `fewer-entries`, accepted: withdrawn the same day by "I
  want to revert the decision on the 80 to 15 entities change".
