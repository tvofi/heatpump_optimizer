# Handover — the open-issues programme

updated-for: 112bd310b5b679d64438fc0fd9a51d33cde693bb

This file is ruled by `dev/governance/rules/writing-for-agents.md` (generated
into `.claude/rules/`, which the harness loads on this path). It holds durable
programme state that a resuming session must know and cannot derive from the
tree in one command. Delivery status is the frozen table in
`dev/programme/plan-2026-09-open-issues.md` plus one
`dev/programme/delivery/<N>.md` per pull request, linked from here and never
restated. **Volatile state is on #3394 and nowhere here**: running seats, open
pull requests and heads, the train queue, today's next action, the open-PR cap
in force, the mandate's id and dates, and closeout counts.
Spent round chronology is archived at `dev/archive/handover-spent-2026-12.md`
and in git history: `git show df1b732a1bc45d6b2878ac481414872bb517ddec:dev/programme/HANDOVER.md`
(pre-stateless rewrite), `git show a77d71fb75:dev/programme/HANDOVER.md`,
`git show b161681af:dev/programme/HANDOVER.md`, and
`git show a77faf30d:dev/programme/HANDOVER.md`.

The reader is any orchestrator or seat resuming cold.

## The seats and who may do what

- **Identity** (decisions 0011, 0013; `CLAUDE.md`). Pull requests are authored
  by `hpo-author` through `tools/pr/app_push.sh`; verdicts post as
  `hpo-approver`; only the orchestrator writes to GitHub, besides the standing
  seats' instruments (`open_pr.sh` for dispatch, `train.sh` for merge). Every
  other seat pushes refs only: a fixer `handoff/<topic>` and `handoff-body/<topic>`
  (`tools/audit/seat/body_push.sh`), a reviewer its verdict on the probe ref its
  brief names. **Commits take the author from the environment**, which beats
  `git config` and `-c`: the session-start hook sets `GIT_AUTHOR_*` and
  `GIT_COMMITTER_*` to the noreply address and a name ending in the session's
  hash, `hpo-fixer 0123456789ab` (`hpo_exec.sh` does in an Antigravity seat).
  The hash is of the session's random id and names no person; `tools/ci/seats.py`
  tells by it whether one session wrote and reviewed. Never set the plain name
  over it. Start the relay and the train from a session's shell: they inherit its
  id, and without one their merges name no session. A `seat name:` line says no
  hash could be had and the plain name stands: commit on. With none of the four
  set, `eval` the hook's `--env-lines`. Check `git log -1 --format='%an <%ae>'`
  after each commit.
- **Standing seats**, each on its own contract in `dev/governance/roles/`, all
  sharing the terms in `standing.md`: `standing-merge.md` (operates the train,
  never chooses what merges) and `standing-dispatch.md` (dispatch, relay,
  verdict confirm). Beside them sits `proposal-triage.md` (opus; a proposal gets
  a ruling before it is routed). The tick and roster seats are retired into the
  `tick-digest` and `roster-drain` beat rows: read the digest, queue roster ops
  for the job. The orchestrator sends queue lines and acts on reports;
  `tools/audit/seat/pulse.py` and the sweep's liveness step restart an absent
  beat. **The orchestrator never runs `train.sh add`, a roster op or a
  dispatch inline** (tvofi, 2026-10-21 and 2026-10-27): it confirms a verdict on
  the bus and hands the merge seat the PR head, the verdict's reviewed head and
  any carry judgement.
- **Seat placement** (tvofi, 2026-10-24 through 2026-11-11). Cloud seats are
  uncapped and fire through `tools/audit/seat/cloud_dispatch.py` and a remote
  trigger; a cloud run is one-way, nothing comes back on SendMessage, and new
  fixers and repair rounds go to the cloud. Local seats carry the work the
  orchestrator must steer (M-and-larger, critical-path, repeatedly blocked), at
  most seven counting fixers, reviewers and the standing ones; **when the local
  1-minute load is far above the core count (the ruling's own figure was about
  50 on 8 cores), L, XL and critical-path fixers go to the cloud too.** A cloud
  seat silent past about 2.5 hours with no ref pushed, or a prompt that fails
  twice on the cloud, is re-run locally after an `ls-remote` guard against a
  late push. Fixers run at medium effort; a mechanical turn takes sonnet or
  haiku; model routing is under the decisions section.
- **The open-PR cap** is the owner's, restated on #3394 each time it moves, and
  it is a count of open pull requests that gates only starting a new roster
  group. `pr_cap.py dispatch-gate` counts in-progress roster groups against
  `HPO_WIP_CAP` instead, which is not the owner's rule: never quote its `WIP
  n/6` as the cap.
- **Record pull requests** (this file, delivery rows, roster batches) are
  reviewed by sonnet. A record seat's checks are `tools/pr/prepr.sh` with no
  closures skip, its CI-predict step, and `python3 tests/structure.py`.

## The instruments in daily use

`tools/audit/seat/INSTRUMENTS.md` is the operator's guide and the only
inventory; look an instrument up there before writing a loop, relay or helper
(`orchestrator.md` section 13). The ones a session reaches for first are the
tick driver (`tick_loop.sh`, `orchestrator_tick.py`), the verdict path
(`bus.sh`, `cloud_dispatch.py`, `cloud_relay.sh`, `review_packet.py`,
`review_carry.py`), the handoff path (`open_pr.sh`, `update_pr.sh`,
`body_push.sh`, `body_patch.sh`), the merge path (`train.sh`, `merge_train.py`,
`tools/pr/app_approve.sh`), the roster (`roster_edit.py`, `roster_sync.py`,
`state_docs.py`), the sweep (`sweep_render.py`, `sweep_template.md`), and
`tools/audit/worktree_gc.sh` after each merge. The critical path is whatever
`roster_lib.critical_path(roster)` returns over the open groups of the roster
(`tools/audit/seat/roster_lib.py`; load the JSON and call it), never the plan
page's date alone. Comments on #3394 and on pull requests are posted with
`tools/pr/gh_comment.py` and read back (`comment-readback.md`).

- **The seat interpreter.** Put the seat venv's `bin` and the repository's
  `tools/audit/seat/shims` first on `PATH`, and set `PYTHON` to that venv's
  `python3`; bare `python3` is 3.11 and `prepr.sh` dies on a PEP 701
  f-string. `tools/audit/seat/seat_venv.sh` builds it and prints where. A seat
  venv's `BASH_ENV` can make an instrument self-test pass vacuously: reproduce
  a red with `env -u BASH_ENV`. A cloud container may not put the toolchain on
  `PATH` either: prepend `/opt/hpo/venv-ci/bin`, run with `env -u BASH_ENV
  PYTHONPATH=tests/hastub`, and through the agent proxy loop
  `?per_page=100&page=N` on the `repos/<owner>/<repo>` path, because `gh api
  --paginate` follows GitHub's numeric-id `Link` URL and gets 403 after page
  one.
- **Anything over about 60 seconds runs detached** through
  `tools/audit/seat/daemonize.py --log <file>`; read the log when it exits and
  do not block a foreground turn on it (tvofi, 2026-10-30).
- **Never `git stash`**: every worktree shares one stash list and a pop can take
  another seat's work. Commit to a scratch branch or copy the files.
- **No `pkill -f` or kill by pattern**; stop only a PID you started. A wait loop
  that `pgrep`s its own pattern matches itself.
- **A GitHub poll is no faster than every 300 s**; prefer `git ls-remote` and
  `git fetch` to REST. Heads of moving refs are read with `ls-remote`, never
  from `FETCH_HEAD` in a shared worktree.

## The mandate

The authority to approve as the owner is a record, read from the API at the
moment of use and trusted nowhere in the tree: a comment by `tvofi` on #3394
(#201 is still read; the gate reads the one the review cites, in its window and
unrevoked, so cite the newest) whose first line is `MANDATE: agents may approve as tvofi, scope
<code-owned|budget-raise|all>, from <ISO> until <ISO>`. Its id, scope and
dates live on #3394 and in the sweep prompt; decision 0013 and its amendments
are the rule. After `until`, decision 0007's per-pull-request owner review is
the rule again.

- **Under scope `all`, the orchestrator approves code-owned, policy and
  budget-raise merges itself** (tvofi, 2026-10-20 and 2026-10-27). Do not park
  a group as waiting on the owner's review. Cite the mandate in the review and
  merge body in the grammar `MANDATE_CITE` reads (`mandate #<id>` or a bare
  `issuecomment-<id>`, never backticked), exactly one id per review.
- **A raise is still searched for.** A budget raise under the mandate owes
  `## Raise justification`: each payment tried and the `Architecture score: dS`
  line `tools/audit/archscore/score.py --diff` printed. The mandate waives the
  owner's signature and not the search (`CLAUDE.md` rule 2). A raise the only
  sound payment calls for is the orchestrator's to rule (tvofi, 2026-10-23); a
  seat's classifier denial of it is not laundered through the mandate, the seat
  is re-briefed or the work runs where the action is allowed.
- **The kill switch is deliberately loose.** `budget_raise_gate.py` voids a
  mandate on any later comment by the owner's account on #3394 that contains
  the stem of the verb "to revoke", in any case, on any line, beside that
  mandate's id. **An identifier counts**: a roster group whose name contains
  that stem also voids it. In any comment posted as `tvofi`, never write the
  stem next to a mandate id and grep the text for it first; say "withdrawn", or
  cite the mandate in a separate comment.
- **What the mandate does not cover**: anything past its `until`, and a change
  to what a seat must do that has no review verdict behind it. While
  `tvofi`'s own latest decisive review is `CHANGES_REQUESTED` the gate refuses.
- **While the owner is away** (tvofi, 2026-10-28): decide by the
  recommendation, record the decision and its reason, never stall on an owner
  flag.

## Merge, train and stamp

1. **Evidence.** `gate` passed at the head, and a `Fix review: merge <sha>`
   verdict from a reviewer who measured this head, or a carry
   (`tools/pr/app_approve.sh --carry <verdict> <head>`; `review_carry.py` says
   whether a moved head needs its own review). `orchestrator.md` section 11 is
   the list. Read check-runs from `/repos/<owner>/<repo>/commits/<sha>/check-runs`
   and not `gh pr checks`, which shows the latest run per check and hides a
   red behind a later green; a context with no run at a head is "not yet",
   never green, and a `CANCELLED` required context is not a verdict (rerun it).
2. **Queue.** The orchestrator picks membership and order, critical path first,
   and hands the merge seat each PR, its reviewed head and the mandate. The
   queue entry's `verdict` is the **reviewed PR head** from the verdict's first
   line, an ancestor of the live head, never the commit `bus.sh confirm` prints
   (that one is never an ancestor, and a wrong value reads as
   `STALE-VERDICT-CARRY`). `verdict_comment` is the comment id read back from
   the API.
3. **Train.** The merge seat runs `tools/audit/seat/train.sh` on its
   `RECOMMENDED` defaults, `batch`, one live train, detached; `train.sh add`
   queues a late verdict for the batch after the one running. **No merge outside the
   train** (tvofi, 2026-10-26): not a budget head, a policy head or a hotfix;
   those are reasons to batch. The one standing exception is a blocked critical
   path or a deadlock, merged by the merge seat with
   `tools/audit/seat/merge_pr.sh --mandate` (tvofi, 2026-11-11). A refusal is
   reported and the head fixed, never landed another way. `--overlap` means the
   train does not wait on `main`'s gate between merges and each car's own CI
   must have run on its current head; batching is the `batch` subcommand, not
   that flag. Never a second train on the same state dir, and never `--allow-red`.
4. **The merge message** is a closing surface (`orchestrator.md` section 4):
   no negated closing keyword, never a custom `--subject`, `preflight.sh` as a
   filter with the intended issues as arguments, then read which issues the
   merge actually closed.
5. **After each merge**: `state_docs.py --push`, the merge's #3394 comment, the
   delivery row (the beat writes it; a frozen PR's own row costs a record pull
   request), the roster `set-stage` through the roster seat, and
   `tools/audit/worktree_gc.sh`. This file is updated in the record pull
   request that follows the merges it records, and `updated-for:` names the
   newest merge the text reflects, one `origin/main` contains (`tests/entities.py` refuses a branch-local SHA, which
   a squash orphans).
6. **If a merge reddens `main`**: a behaviour change in the merged diff is
   reverted first and diagnosed after; a failure the diff cannot reach is
   established as such and is its own issue.
7. **Stamp.** The orchestrator stamps, `stamp.py --push --push-key <deploy
   key> --known-hosts <file>` (the stamping host holds both; the stamp seat's
   brief names them), never by hand and never in a branch; the closure stamp is
   `--round-close <N>` with no `--bump`, and `--bump major` always refuses
   (decision 0016). It refuses a `main` whose `ci.yml` push run's
   PRODUCT verdict (the machinery jobs left out, `tools/ci/gate.py`) is not
   green (`--allow-red` takes the cause in the release notes and on the
   coordination issue, and per the owner's standing ruling only while main's gate
   is still pending, never over a concluded red), a window with a merged PR
   lacking its row (`--allow-rowless`, with `--no-flush` to skip the record
   flush and the record beat dispatched after the stamp), and notes omitting a
   merged PR. `--dry-run` runs rules 1 to 6 and the register generator on a
   temporary copy; rule 7 (claims) runs on the stamp commit, before the push:
   `python3 tests/env_drift.py --claims-only HEAD^1`. The deploy key's SSH
   on port 22 can time out from the stamping host: route `github.com` to
   `ssh.github.com:443` and verify the host key against GitHub's published
   fingerprints. A stamp empties both claim files (`claims-for:` becomes the new
   version), so a pre-stamp handoff that added a claim line has it wiped and
   must re-claim after the stamp.

## Decisions taken — do not relitigate

- **`main` is guarded by two rulesets**, read from
  `/repos/<owner>/<repo>/rulesets/<id>` and never from here: `main-protect`
  (22628467), `main-protect-checks` (23698884; the required checks, one
  approving review, the code owner's review per 0009 step 6);
  `release-tags-protect` (23937752) guards the `v*` tags. Rollback is one DELETE per ruleset.
  **Before adding a required context** confirm it reports on a pull-request
  head and not only on a push to `main`: one that never reports blocks every
  merge, a matrix change is a required-set change, `skipped` and `neutral`
  satisfy the rule, and a scheduled context made required blocks the merge that
  would repair it. `GET /repos/.../rules/branches/<branch>` is not
  bypass-aware: test a bypass on a probe branch with its own ruleset, both arms.
- **CI is one umbrella with one required check.** `.github/workflows/ci.yml`
  calls one file per unit, each check reading `<stem> / <job>`; `gate` is the
  only required context (`tools/policy/fixtures/required-contexts.json`),
  moved by `tools/ci/ruleset_cutover.py`. Autofix jobs dispatch `ci.yml -f pr
  -f base` once; the stamp precondition is the latest `ci.yml` push run's
  PRODUCT verdict on `origin/main`. The approve steps and `approve_held_runs.sh` stay
  until M-3 decides (design `archive/probe/design-ci-rev4`, review
  `archive/probe/design-ci-review5`).
- **Model routing is Claude seats, per roster group** (`fixerModel`,
  `reviewerModel`, the `model` object). tvofi, 2026-09-09: Opus for
  orchestration, architectural fixes and review, survey, judge and production
  fixes; Sonnet for tests, tooling, docs, records and read-only reporting.
  **Superseded for L and XL groups** (2026-11-11 and 2026-11-12): L and XL work
  follows the roster `model` routing, and a reviewer's model is at least the
  fixer's. A model trailer on a merge or a stamp is the session's model, not a
  routing event.
- **Merges land as merge commits** (0010); the merge body defaults to the pull
  request's title, so a closing keyword in a title reaches `main`. A closing
  keyword in a branch's commit message closes the issue when it reaches `main`,
  though the pull request lists no link.
- **Never re-gate an unchanged head.** A terminal CI result at that head is the
  gate evidence. Local runs exist for what CI cannot produce: the mutation
  proof, the failing test at the merge base, the finder's harness at both ends.
- **`_helper(self, ...)` is refused** as a decomposition: since #1686
  `tests/structure.py` prices a module-level helper handed the coordinator like a
  method, so the move erases no reference.
- **#387 was fixed with the `env_drift` shape**, not by growing `alt_basins`
  nor lowering the coverage floor: tree and merge base in one run, computed to
  computed. The coverage floor is a literal, not an environment override.
- **The #1058 tie-break: a body long from disclosed self-corrections is
  re-cut by relocating them here.** `fixer.md`'s re-cut and *cutting evidence
  is never compliance* pointed opposite ways; a disclosed self-correction is a
  correction to the record, so it moves into this file and nothing is cut.
- **A pull-request body carries `## Figures`** (#676). The detector resolves a
  file name to an artefact; the looser one, any number near a file name, was
  refused for reading a date and a line count as caps. The body is one live
  object: every head's contract job reads the current body, so a red at a
  superseded head is the instrument, not the commit.
- **A coverage ratio over an open set of mutation carriers is not a figure**;
  the denominator is unbounded, so state the class. A figure about the
  document it lives in is derived beside it, at the head.
- **A generalised vacuous-acceptance-arm detector is refused on cost** (#3394
  predecessor comment 5720829142): three classes (a harness decoupled from the
  mutated code, an under-specified environment precondition, a false prose claim
  no mutation proof addresses) needing different logic per class, against a
  defect costing about one review round. The refusal owes its qualifier: the
  catch rate rests on an attentive seat. The instance found after it, #1126: a
  check carried a retyped copy of `VERDICT_RE` that diverged from
  `web-fix-wave.js`'s and its null control passed on either regex; the fix
  executes the source's own literal. Do not re-propose without new information.
- **Two of wave 1067's deferrals stand** (plan
  `dev/archive/plans/plan-1067-rotenso-inputs.md`): no zone-2 supply slot, since
  the two-zone model carries one flow temperature and no per-zone emitter law;
  the flow-lift bias stays one-sided so the scalar and batch COP paths agree.
  Ended: the new option keys are now card slots (`setup_slots.SLOTS`), and
  W1067-POST1, the pre-fill on adding a heat-pump device, shipped (#1155,
  #1156).
- **dp 107 is read two ways and stays unresolved without a reading from a live
  install of the device**: make-all/tuya-local (`4551357`,
  `devices/fisher_water_heatpump.yaml`) reads it as the tank's current
  temperature, tvofi/tuya_heat_pump (`fda9bed`, `models/000004k4z6.py`) as the
  wired controller, tank on dp 26; both readings are pinned in
  `tests/features.py`. A DP-keyed localtuya table is refused for the same
  reason, a DP number is not identity, unless a firmware signature proves the
  device.
- **A mold floor outranks away** (tvofi, 2026-11-01): the precedence stays and
  the away status and the savings view say when the floor limits away savings.

## Corrections to the record

- **This file is not policy and no budget reads its text.** It sits outside
  `POLICY_GLOBS` (owner, 2026-09-16), so a record pull request touching only it
  owes no `## Approval` and no code-owner review. `policy_budgets.json` names it
  in `roles.record.opens`, which charges the rules that path loads, not the
  file. The residual is a reviewer's: prose moved here leaves the corpus.
- **The "34-key `data` payload" is wrong**, as is any count of it; the freeze
  is enforced by `tests/features.py`'s symmetry check and the `coord_*` goldens.
- **The `hpo-ledger` bypass on `main-protect` is gone**: a read of that ruleset
  on 2026-10-21 returns no bypass actor; 0011 still records the decision as the
  owner's.
- **Leave both claim files exactly as you found them** (#662). "Always
  byte-identical" was refused (#600 rightly carries claim lines), then "empty
  on a branch that claims nothing": a squash applies that deletion to `main`
  and carries another lane's claims off, measured four times.
- **A file reported missing was there**: the seat listed a checkout on a stale
  branch. Check existence with `git show origin/main:<path>`.
- **The subject enumerator missed merges and invented them, and the errors hid
  each other.** Compare sets, never totals; the API enumerator is the default.
- **An empty diff over `tests/` and `custom_components/` does not mean no gate
  is owed** (#1122): derive scope from `closure.py select`, never from
  top-level directories.
- **Wave 1067's merged bodies carry figures their reviewers could not
  re-derive**; the bodies stay, this is the correction. #1150's "22 other
  configs" is 21, and its empty-signature predicate returns `True` on
  `all(())`, unreachable today and a trap for a future table. #1152's "253.3 µs
  per drive" measured 72.4 µs on the reviewer's driver; the verdict holds at
  both. #1153's "256 production lines" is 281 under the body's own rule, and
  its "0 `mypy --strict` errors" is unavailable, not true or false; CI's
  `typing` check is the answer.

## Traps that cost a session

A trap that has acquired a mechanical detector is a one-line pointer to it:
promotion, not cutting. The detector must fire when the trap would bite, in
that trap's mode, and each graduation owes a mutation proof in its own pull
request.

- **A merged body that defers a part to "a later pass" holds nothing.** Before
  closure, for every merged body that says "outside this pass", find the ref or
  carry that holds the remainder, or dispatch it.
- **A restart refreshes a silent sensor's timestamp, so staleness is
  under-read**: any age-based guard on an on-change feed that reads
  `last_updated` is reset by a Home Assistant restart. Read how the product
  derives the age (`INPUT_MAX_AGE_MINUTES` and its consumer) before choosing the
  fix.
- **A reboot leaves dead seats' worktrees holding pull-request branches.**
  `update_pr.sh` detaches only a clean worktree under the state directory that
  holds nothing `origin` lacks (outside an instrument's own, one no live process
  holds); detach any other dead seat's worktree only after verifying `git -C <worktree> status
  --porcelain` is empty, its HEAD is on `origin`, and no live process has its
  cwd inside it.
- **The cloud environment id is not stable.** Read `list_start_targets` before a
  fire batch and after any outage; an id held in state is a claim, and a fire
  with no sources dies in about 20 seconds reading "succeeded".
- **Parallel text groups rewrite the same keys, and a clean merge hides it.**
  For shared `strings.json` and translation keys, the `git merge-tree` of the
  two heads is the oracle and the wording true of the code wins; schedule
  documentation verification one group per document surface, never parallel on
  one file.
- **Closeout refuses bare citations of refs it will delete, and the retarget is
  a file rewrite, not a roster op.** `tools/audit/seat/closeout.py` step 1 greps
  policy, workflow, roster and root files at `main` for bare handoff/review/probe
  refs in the delete plan; rewriting a citation to `archive/<ref>` satisfies it.
  The doomed set moves with tip age, so fetch every head (`git fetch origin
  '+refs/heads/*:refs/remotes/origin/*'`) immediately before each dry pass and
  read `keep-young-tip` before trusting `step in-main: ok`.
- **A cloud seat's liveness is not in `list_runs`.** `last_event_at` equals
  `created_at` for live sessions, so read the last timestamp of the run log.
  A cloud command has a bound near two minutes (a long chained `sleep` ends
  exit 137): a cloud brief should say so.
- **A killed agent never writes its own `state at stop:` comment**, and a
  subagent does not survive a session restart though its report does
  (`tasks/<agentId>.output`; `ListAgents` goes empty without notice). On
  resume walk the session's branches and open pull requests, post the owed
  notes, and read the report before re-dispatching. **No detached loop survives
  a host reboot**: restart each from the tree and re-read the queue.
- **A daemonized instrument with a silent log is not a dead one.** The
  wrapper's `dup2` makes stdout a block-buffered file; the entry line-buffers
  and announces itself first; rehearse a launch fix under the incident's exact
  wrapper.
- **A stand-down note and a committed roster can disagree; origin is the
  tiebreak**, the pull request's own comments. A roster's `resume.stage` and
  `resume.branch` are a seat's claim: read the ref (`standing-dispatch.md`).
- **A gate cannot be its own witness.** When the subject is the selection
  machinery, the selection that runs is chosen by what is under test (#356).
  A check whose failure is visible and one whose failure is blocking look
  identical in a passing run.
- **A figure from another artefact is not measured until you run the thing
  that produced it**, and a figure in prose whose referent is a function of
  `origin/main` is stale by construction. Derive it; `COUNT_RULES` in
  `tools/policy/counts.mjs` refuses prose disagreeing with the artefact, and
  `brief_lint.mjs` runs it over briefs. A body's count of its own diff comes
  from the diff, by mutating the artefact and reading the detector.
- **A fix is verified against the instance demonstrated, not the property
  stated.** `tools/pr/preflight.sh` catches none of the instances measured; a
  record or policy artifact has no standing property-quantified instrument, so
  a reviewer of one measures the property.
- **A repair that makes a window, set or diff empty by construction passes for
  the wrong reason.** Force the precondition back to false and check the arm
  reddens (#1115).
- **A branch can be stale against main invisibly in its own diff**: a move
  reverting a fix that landed inside the moved lines, or a stale claim or
  budget table, or a citation and referent split across branches. Check
  three-dot against current `main`; **prose is not a pin**, so re-anchor.
- **A clean merge is evidence of no textual overlap and nothing else.** Verify
  by parsing the result, sweeping every shared file for main's lost lines (0
  lost, named budget cells excepted) and, for add/add conflicts in
  `tests/features.py`, proving the union keeps every `R.check` name of main.
- **A main-only ratchet red hides behind per-PR grading, and two such reds
  deadlock each other.** The resolution for mutually blocked ratchet re-records
  was cherry-picking one re-record verbatim onto the other and closing the
  first as superseded (#2173, `dev/audit/rca/R9-CI-BUDGET-RERECORD.md`).
- **Rate-limit 403s arrive disguised as red lanes and missing runs.** At
  saturation (`dev/audit/rca/install-ratelimit.md`), the fix is a **recarry**, a
  new merge commit at the live head that re-fires the events with the verdict
  carried (`app_approve.sh --carry`), not a rerun of the failed lane.
- **"The pull request is open" is not a handoff.** The freeze starts at
  handoff and only the orchestrator, the merge-main bot or `--carry` moves the
  head; a head moved under a live
  review costs it (`orchestrator.md` section 7). One record per merge, and live
  state on #3394.
- **`prepr.sh` gates `## Head` against the LOCAL head and `pr-contract` gates
  the REMOTE tip**, so a pull request that writes its own record file pushes
  twice (#1116, #1121): `open_pr.sh` names both heads under `## Head`, and a
  row-only commit carries (`review_carry.py`). Answer a red at a superseded head
  in the body; at a third instance `defect-root-cause.md`'s recurrence trigger fires.
- **`policy_lint.mjs --budgets` exits 0 whatever it prints**; the bare
  `node tools/policy/policy_lint.mjs` refuses. A mutation proof driven against
  `--budgets` proves nothing (#1123).
- **A verdict that does not parse loses its routing class.** `web-fix-wave.js`'s
  `VERDICT_RE` anchors on `^Fix review:`, reads the first line only and takes
  `<class>` from the closed `VERDICT_CLASSES`. Post the first line bare; read
  the class list from the file.
- **A coverage check can run a guard's line and pin nothing.** Assert the
  mutation's occurrence count before applying it, use only-arm inputs, and
  never assert equality against a production structure. **A mutator not
  armed with `mutant_guard` restores only on a clean exit** (an armed one also on
  SIGTERM and SIGINT): check `git status --porcelain` when you stop one.
- **A sectioned config-flow field resolves its label only at
  `step.<id>.sections.<s>.data.<field>` and `data_description`**, with no
  fallback to step level (#1111).
- **A worktree shares the repository's config and refs with every other
  worktree.** Throwaway git experiments go in a standalone clone under
  `mktemp -d`. `worktree_gc.sh <owner/repo>` collects detached, clean worktrees
  over an hour old whose head `main` or any remote ref holds, an open pull
  request's head included: lock an audit worktree with `git worktree lock`, never an untracked root marker.
- **A leftover sweep reads part of a row.** In a table row every cell, in a
  bullet the leading verdict, both dropping quoted and backticked text first
  (#690, #678). A blank line ends a markdown table; ground truth for a render
  question is GitHub's `/markdown` endpoint.
- **zsh**: assigning to `path` destroys `PATH`; `${PIPESTATUS}` is empty (use
  `pipestatus`); `date -jf '%Y-%m-%dT%H:%M:%SZ'` parses UTC as local, so
  compute ages with `datetime.fromisoformat` and explicit UTC `now`; backticks
  inside double quotes run command substitution (pass `--body-file` from a
  quoted heredoc).
- **A replacement matching a prefix leaves both halves in one line, and an
  anchor matching the first occurrence inserts in the wrong section.** Assert
  the full construct replaced and anchor on a counted string.
- **A comment bumps a pull request's `updated_at`**; the body-edit clock is the
  `CI` run list's `edit` runs (`[edited]`).
- **A record's own fields are checked by almost nothing** (#687).
- **Re-pointing a branch chain by position after a rebase drops a commit.** Map
  by commit subject and verify the tip's pin count.
- **Six instruments reported rather than measured** (#341, #347, #354, #350,
  #357, #510): watch for the pattern across instruments, not only individual
  bugs.

Graduated, one line each:

- **One CI runner is not the fleet** (#387): `tools/policy/policy_lint_envmatrix.mjs`.
- **The machinery a handover depends on is code nobody ran** (most of `.claude/` is
  `INERT`, `tests/closure.py` `INERT_EXCEPT` naming the rest): `tools/policy/check-wave-script.mjs` and `policy_lint --hooks`.
- **A shallow checkout fails a driver on the clone, not the tree** (#901):
  `tests/entities.py` refuses a history-reading driver at depth 1.
- **A shallow clone turns "commits ahead" into fiction**:
  `.claude/hooks/session-start.sh`.
- **A one-sided cap and a growing document collide across branches** (#608,
  #607): `policy-docs`'s `[budgets]`.
- **A citation repointed to a commit that resolves but lacks the file is worse
  than a dead one**: `policy_lint`'s `citations` for the corpus, `brief_lint.mjs` for rosters;
  elsewhere `git cat-file -e <sha>:<path>`.
- **A blank line ends a markdown table**: `policy_lint --record`'s `table` check
  over both disposition documents.
- **A sectioned config-flow field's label**: the schema-derived, no-fallback
  assertion in `tests/entities.py`.
- **A new option key derives into `config_flow._ABSENT_FALLBACKS`**, or every
  options-page visit writes it (#1107): `tests/config_flow_steps.py`.

## Round 13

Round 12 is released as v12.0.0 (tag at `d04c3bef18`). Round 13 is open; its
roster is `dev/programme/rosters/wave-r13-groups.json`, maintained on branch
`handoff/audit-r13-roster`.

- **Product work prepared before the round** is on `origin` (`git ls-remote
  origin '*r13*'` lists more: claims, comms and tooling; the owner waived the
  4-branch cap for round 13): `design/r13-per-room`,
  `design/r13-per-room-r5`, `design-verdict/r13-per-room`,
  `handoff/r13-nzone-proto-p1-p3`, `handoff-body/r13-nzone-proto-p1-p3`,
  `handoff/r13-nzone-p4-v1`, `-p5-v1`,
  `-p6a-v1`, `-p6b-v1` and `-integrated-v1`.
- **Audit scopes** are `dev/audit/config/scopes.json`; `python3 -I
  tools/audit/check_scopes.py --repo . --round 13` fails until the round's start
  evaluation is in the tree.
- **Start evaluation** is pull request #5044, carrying the owner's 18 answers
  in `dev/audit/yardstick/round13/EVALUATION.json`; it is not in the
  `updated-for:` commit and merged after it, as `3080188d92`.
- **Finder coverage** is merged: the wave-check change it needed as #5039
  (`9fdad610b6`), the policy change as #5037 (`112bd310b5`).
- **Help page** (`R13-HELP-PAGE`): the design is approved at
  `1670858cb9ec5a4a03851ffb8ce70f0845539301` (`design/r13-help-page-v4`). Who
  in the household may read the page is the owner's open decision.
- **Finder seat routing** goes on #3394 before the first finder is dispatched;
  when finders may start is in `dev/programme/RULINGS.md`.
- **Home Assistant dependency changes** (`R13-HA-DEPS`), all three on
  `main`: #5041 (`f0bc7a277d`), then #5042 and #5048 together
  (`9b111749ab`). #5048 stands on its own delta review at `52fc2a7f85`.
  Open: automatic merging stays off until its trial run is read.
- **Card design** (`R13-CARD-HOUSE`) lies on the lead's Mac under
  `$HPO_STATE_DIR/r13/card-polish/house/` and in the owner's artifact; no ref
  holds it. The older mockups the owner holds are not in the tree.
- **Stand-in floor before any push or merge** (the `v11.3.4`→`v11.3.5`
  lesson): `node --check` on the card's `.js`; `plan_view.py`, `card.mjs`,
  `setup_qa_render.mjs` and `card_drift.mjs`;
  `dev/audit/rounds/round6/D11/fix/codeowners_gap.py --check`;
  `policy_lint.mjs --budgets`; `class_ratchet.py`; GitHub `tests / typing`.

## Owed

- **Policy edits noted previously and not yet landed**: `fix-review.md` has no
  step for an `ABSENT` check (a pull request whose workflows never queued shows
  no red); `fixer.md` owes the finding that a probe building its own input can
  build the complement of production's (#591's seat).
- **Post-hoc reviews from 2026-09-07**: #591, #592, #596, #602, #603, #605 and
  #569 merged without an independent verdict at their final head, and #606 with
  none as a red-`main` repair. **#603** is policy whose approved form changed
  twice after approval; **#596** introduced `tests/typing_budgets.json`, the
  baseline every typing tranche ratchets against. No review record in
  `dev/audit/rounds/` covers them (`grep -rln 'typing_budgets'
  dev/audit/rounds/`), so they stay owed.
- **An instrument over the plan's open-issue dispositions, or a decision not to
  build one.** `recordRegion` reads the plan's `## Delivery status`, the
  delivery rows and this file; `## Open friction issues — dispositions` is read
  by no check.
- **`tests/typing_ruler.py`'s docstring still says the pinned toolchain is one
  "which no gate lane has"**; `HPO_TYPING_PYTHON` re-execs the pinned mypy half
  through `run.sh`.

## The machine this runs on — measure it, do not read it

A seat's box is not the owner's. Measure your own (`nproc`, `command -v gh`,
`python3 -V`); `tests.yml` matrixes `fast` on 3.14 alone, CI is the
authority for the browser lane, and `git branch --show-current` beats trusting a
path. **A 403 is not always the repository's answer**: "Resource not accessible
by integration" is a token scope; "not permitted through this proxy" is the
environment. Recording the second as the first sends a reader to change what was
never the obstacle.
