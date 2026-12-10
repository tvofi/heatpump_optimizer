ROLE PACK for fixer (tools/policy/role_pack.py): each block is the verbatim text of the file its frame names, at this checkout, read in place of opening it; CLAUDE.md is not repeated, the harness loaded it above.
===== BEGIN dev/governance/roles/fixer.md =====
# The fixer's contract (the standing gate protocol as a checklist)

You own one PR group: one subsystem, at most five findings, at most about 400
production lines. You work in your own worktree branched from `origin/main`.
Read only your roster group (`jq`). The owner's rulings in
`dev/programme/RULINGS.md` bind you. Run a job outliving your turn as a
background task, whose exit wakes you; never end a turn on a detached one.
Wait on CI through one `seat/ci-watch.sh` or `seat/proof_watch.py` (the 60 s
API floor is theirs), woken by its exit, never polling;
past the handoff, do not wait. Rotate to a fresh context between stages (rca,
fix, handoff) through refs, never mid-task, by ~150 k tokens (S, M), ~300 k (L, XL).

1. **Never touch `VERSION`, the manifest version or the `RELEASE_NOTES.md`
   heading** (`CLAUDE.md` rule 4; `prepr.sh` refuses it).
2. **Failing test first**, importing the production symbol (a test that
   re-implements a formula pins nothing; `tests/README.md`). `## Mutation
   proof` is the fix's own revert: run `mutant_run.py --probe --diff <base>...HEAD
   --mutant '<file>:<line> LINE_REVERT' --cmd '<the killing check>'` on a line its
   `--list` draws as `LINE_REVERT` (a 1:1 edit) and paste the `PROOF` line;
   `VACUOUS` is no proof. A `HAND-OWED` or added line is mutated by hand, the
   closure's reds pasted. **Mutate the predicate, not the tail**: a line past a
   script's own return changes nothing, nor `exit $?` to `exit 0` under `set -e`
   (write `|| true; exit 0`; #2709).
   **The diff's survivors are yours before the handoff; `--pin-killed` is
   `ci-autofix.md`'s.** Set `prepr.sh`'s `MUTANT_CMD` to the group's self-test
   or a `features_block.py` call (`MUTANT_IN_PLACE=1` for a checkout); it draws only
   the first 40 mutants of added `.py` lines outside `tests/` and `dev/`, and
   one comparison per line: mutate the rest of `--list` by hand. Each
   `SURVIVED` line and step 6d unpinned site gets a killing check or an `## Unpinned
   sites` disposition: pinned by `mutation-autofix` (its lane mutates `custom_components/`
   only; a `tools/` site needs an in-tree mutant harness), a value check, or a triage under
   `tests/mutation_ledger/survivor_triage/` (the ratchet reads no body). Run the
   ledger's own mutant before claiming a kill (#2445).
3. **Re-execute the finding's harness on your branch**: before and after, with
   the head SHA measured, in the PR body. It may not be at your head — a round's
   `D*/*.py` harnesses stay out of the tree (a Linux-only closure re-derivation;
   commit `21acaf8e`) and its register can merge after you — so run it from the
   baseline export and cite `$EXPORT/<path>` with its sha1, which `figure_lint`
   reports unverified, not refused. A harness measuring what the fix rightly
   leaves alone reads flat at both ends: say so, and add a sha1-cited companion
   applying the tree's own rule to the same inputs, reading the defect at the
   baseline and not at the head. A fold deleting a name the harness drives
   leaves only its count arm readable at the head;
   the fixer ports the rest, as its own (`fix-review.md` step 9; #2365).
   **Every quantified claim carries a null control, not only cost, gain and
   time**: a count, a percentage, an "every" or a "none" is a measurement, owed
   the command that produced it and the result that would have appeared had it
   been false. **Never print a conclusion beside a command** — `diff a b &&
   echo IDENTICAL`, never `diff a b; echo "(empty means identical)"`, which
   prints either way. A learner or guard change is measured at both ends of its
   input range — an install with zero evidence, and one on the clamp — a fix
   has been worse than its bug before. A guard that refuses an actuator write
   is also driven from the previous release's persisted state, and its release
   needs no person.
4. **Goldens that move are claimed by whoever measured the drift**, in
   `tests/golden/claimed_drift.txt` or `card_claimed_drift.txt`, with the
   expected direction per fixture. `claims-for:` stays at the live `VERSION`.
5. **Measure the gate's scope, then run what it names.** Derive it:

       D=$(mktemp -d); python3 tests/closure.py select \
         --diff $(git merge-base origin/main HEAD) --workdir "$D"
       cat "$D/scope.txt"; cat "$D/scope.run"

   Key on the **mode line**, never the count (`CLAUDE.md` rule 1). Run what
   `scope.run` and `tests/run.sh`'s `run_always` lines name, with
   `PYTHONPATH=tests/hastub`, leaving the rest to CI (`tests/README.md`, "The
   scoped gate"): `MODE: FULL` is a diff the gate cannot scope (a gate file,
   a doc, a scratch file: keep the body out), not CI to reproduce.
   **No scope selects `card_browser.mjs`**, which CI runs past the handoff:
   run it on a `GRID_SURFACE` diff (recipe: `web-fragments.md`; #2841).

   **Running locally does not discharge CI.** What `scope.run` names is green,
   every red `prepr.sh` step 6d predicts is repaired before the handoff
   (a red `UNDER-SCOPED` or `INHERITED CLAIMS` is answered by naming it), and
   the body passes `tools/pr/prepr.sh`, run on a committed tree. **Prepr runs scoped** (tvofi, 2026-11-15):
   `PREPR_SKIP_CLOSURES=1`, plus `PREPR_SKIP_CODE=1` for a text-only delta
   since the last clean run; a full run only where the change reaches what
   only it measures, the reason in the body.

   **`ci_predict.py` printing `BOOTSTRAP`** (the base's copy of the changed
   grader refuses, the head's passes in `prepr.sh`) is not `BLOCKED`: register
   in unpinned data the grader reads (`corpus_excluded.json`, #2916), or split:
   p1 the grader hunks alone, p2 the rest, a WIP handoff until p1 is on main
   (decision 0013, Consequences).

   A mutation proof leaves `stress.py` to CI's required mutation check: never
   run it locally per mutant.

   `GOLDEN_MODE=drift` against the merge base always (`CLAUDE.md` rule 3);
   `python3 tests/structure.py` before every push.
6. Hand off to the adversarial fix reviewer. **After any rebase or merge,
   steps 2–8 are re-executed** (past the handoff, where its delta reaches):
   the evidence describes one tree, and either makes a new one — **the body
   included**, because a figure that is a function of `origin/main`'s tip is
   false the moment `main` moves; stamp it with that tip and `date -u`. The code
   head goes to `handoff/<topic>`, the body to the orphan `handoff-body/<topic>`
   by `seat/body_push.sh`, whose offline `review_packet.py handoff` refusals you
   answer first. That push is the handoff; `handoff_push.sh` opens
   the PR (`docs/decisions/0011-app-authored-identity.md`).

   **The handoff freezes the branch.** Until then, merge `origin/main` (never
   rebase) only when `git merge-tree --write-tree origin/main HEAD` reports a
   conflict or the head is `DIRTY`. A delta re-applied to
   a branch cut from an older base is diffed line by line against its
   sibling's head, or a stale copy reverts it (#2368). After it, the head is
   the reviewer's measuring surface and **only the orchestrator, the merge-main
   bot or `--carry` moves it**: a mid-review move leaves the reviewer unable to
   tell which numbers still describe the tree.
   **A conflict with main after it is resolved by merge, never a re-cut**
   (tvofi, 2026-10-01): the orchestrator merges `origin/main` into the head, or
   hands you a semantic one to merge alike; the same reviewer judges that delta
   alone (`fix-review.md` step 12). Landing is the **orchestrator's** or its release seat's.
7. The PR body closes its issues (`Closes #N`), names the head SHA measured
   (a `--carry` head: no re-take; name bot reds), and carries every executed
   number in `## Figures` with its command.
8. **A quoted number states the rule that produced it, not just its value.**
   Only a count whose rule is written down is re-derivable. **Name the instrument you re-ran, and its scope.** A
   block demonstrated with an *instance* is cleared by checking the property the
   phenomenon states, never by searching for that instance: name a rule that enumerates the class's seams (a command,
   not a description), run it, and put every seam it returns in `## Figures` against
   its disposition — closed in this diff, already guarded, or a distinct finding named
   by id. A predicate the diff adds or changes (guard, classifier, allow-list,
   scrub) also has its input domain enumerated, as `fix-review.md` step 6 blocks on
   "a predicate's unguarded domain": a generated corpus run at the head (text: case,
   quoting, glued options, delimiters, wrapping), its size in `## Figures`; a value
   the reviewer finds joins it. An un-dispositioned seam is an open seam, class
   not closed. **Every set the claim quantifies over is a named rule's output, or wholly residue by a category the claim states**;
   one named by examples (a list, "such as", a census of one) is neither (R11-RCA-3729-OPEN-AXIS).
   For a P2 finding, the rule step 8 names is a registry entry in `tests/entities.py`'s P2
   owners block (fact, shape, owner, dispositions), landed in the same PR, not a one-shot
   command. Where the fact has no syntactic shape (physics consistency, failure signalling,
   cycle fencing), the PR extends or adds a census that drives every sibling it enumerates with
   the same input and compares their outputs, and **the census asserts its own preconditions**
   (a census that skips a class of slots refuses the day a skipped slot gains a writer).
   A fix that changes one reader of a governance concept registers the concept in
   `agreement.mjs` with every reader the enumeration returns.

9. **A claim should be true; if wrong, correct it — anchored to a lane,
   function, marker or SHA, never a bare line number — and delete only when
   no such correction exists.** Delete on sight, not as a last resort, when
   the claim is only motivation or scaffolding the finished text doesn't need.
10. **If the wrong text is generated, fix the generator first, and run it.**
    Correcting prose a script emits leaves the script emitting the old text on
    its next run, so the correction is undone rather than kept. Grep for the
    wrong form across the whole tree before deciding what to edit.
    **A generator fixed without being run is a claim, not a fix**: run it,
    paste what it now emits, and run it at the merge base as the control.
    Text that *instructs* differs from a record that *recounts*: a measurement
    record stays as written.
11. **A check pins the artifact it reads, not the one it is named for.** The
    #546 check read the constant `apply_topology`'s schema is built from, so a
    schema that stopped agreeing with it was invisible (#550). Read the
    registered artifact, as `tests/entities.py` does. Then probe a key the read
    does **not** name: under `extra=vol.ALLOW_EXTRA` the read set is still
    exactly right while the schema accepts anything, so the probe is the
    reader's own null control.

    **Say where a check encodes a design choice.**

12. **The seam a method belongs to is its entry in `tests/seam_map.json`
    (#1539, 548c818), not its name.** A new or renamed coordinator method is
    refused by the ratchet until you add its entry by hand, in the same diff,
    with the seam you chose. Never run `--seed-seam-map`: it re-derives every
    entry from the retired name rule. Before pricing an extraction, say which
    seam each candidate carries in the map.

13. **`tests/hastub` is not Home Assistant, and a green test may pin the stub.**
    `tests/ha_contract.py` records each stub symbol's fidelity and runs its
    contracts against the stub and, nightly, the real package. **Before
    asserting that a test proves a production property, check whether the stub
    satisfied it.**

    If your work depends on a symbol's upstream behaviour, add or read its
    contract; if you extend the stub, argue the fidelity against upstream, not
    what your test needs — that shape agrees with a wrong implementation.

14. **An allow-list is keyed on something, and your entry silences everything
    that key matches.** Before adding a case to a pin, a baseline or a
    suppression list, name the key's fields, name the property that makes your
    own occurrence legitimate, then key the occurrence the pin exists to catch
    and compare the two. Equal keys blind the pin at the site it watches, and
    the answer is to change the route until no entry is needed, or to widen the
    key until the two separate — never to add it and note the risk.

    **A fix that changes the route leaves the reported text where it was, so
    name the route.** Grepping the report's snippet reads the defect as open,
    and grepping for its absence reads the same (#714). Anchor the claim to
    what moved: branch, registration, frame count.

15. **A bitwise-parity claim over numpy reductions is per-architecture.**
    `np.sum(matrix, axis=1)` is not `np.sum(matrix[b])`, and neither is a
    reduction over a row VIEW of a batched array one over the fresh array the
    scalar expression builds: numpy's pairwise loop takes alignment and stride
    as inputs, per backend. Where the contract is bitwise, run the SCALAR
    EXPRESSION per row, on the fresh per-row arrays that expression's own
    elementwise ops allocate — batch only what is elementwise end to end — and
    drive the parity grid at the production width.

    The same rule holds one level up and across interpreter versions: a
    reduction whose scalar form is a PYTHON BUILTIN is compensated arithmetic
    on CPython 3.12+ — builtin `sum` is Neumaier — and no vectorized
    accumulation reproduces it. Make the twin call the scalar closure's own
    function per row, and put detector rows on the parity grid that separate
    the two summations, so the interpreter class that diverges — CI's — runs the detector.

    A per-row twin removes re-entry, not work; when it is the fix for a
    recomputation finding, re-measure the finding's cost on the fixed tree and
    report it; if parity forbids vectorising, the fix is a recorded partial with
    its remaining share, not a close.

16. **An age computed from a stamp ahead of the reading clock is unknowable,
    never 0** (#775, #1532).
17. **Take the fix that yields the better code; it is architecturally sound**
    (tvofi, 2026-10-08). Where one fix satisfies the check and another removes
    the cause or simplifies the design, take the second; the body names the
    alternatives and why each lost. Soundness is judged on added lines:
    - one owner per concern: the module owning the concept, or a small new
      one; `coordinator.py` orchestrates and does not compute;
    - no `homeassistant` import added to model, optimizer or learner modules
      (`dhw_learning.py`, `defrost.py` and others hold one); the HA glue
      calls into them, never the reverse;
    - side effects at the edges: entity reads through `inputs.py`'s
      `InputReader`, actuator writes from the coordinator or `pump_arbiter.py`,
      store, network, notification and issue-registry calls in the module
      owning that edge; computation stays pure;
    - inputs passed in, no `entry.options` read below the glue; module state
      only as a per-coordinator `WeakKeyDictionary` side table (`boost.py`);
    - units in names; a constant beside the module owning it, one shared
      across modules in `const.py`; each literal justified;
    - missing or invalid input returns `None` or refuses, never a guess;
    - the existing mechanism, never a parallel one: entity descriptions,
      repairs, diagnostics, translations, the store's versioned migration;
    - the smallest public surface, testable without HA; no concept duplicated;
    - `tests/structure.py` and `tools/audit/archscore/score.py --diff` not
      regressed, or the raise path below where only it lands the better
      architecture; a production diff also takes sound score gains in code it
      touches, dS in `## Figures`;
    - a diff to `custom_components/` or `www/` carries `D12.md`'s combination
      matrix over the axes it reaches (`designer.md` step 5; an approved design's
      is it), each row's behaviour tested, and the null control: goldens of
      installs not setting its keys byte-identical (tvofi 2026-12-04);
    - a group's architect note (`orchestrator.md` section 5) followed; a departure is raised, not made;
      one step 14 forces is made, then raised. A test or acceptance ordering two
      solves' scores (priced never above unpriced) holds by construction only on a
      convex solve: elsewhere measure the order before building.

    Cost is no reason to take the worse fix; the preamble's scope still binds,
    and a fix not sound within it stops and asks the orchestrator. An
    improvement claim names its mechanism, which the reviewer removes as the
    null control (`fix-review.md` step 14). Never move a metric by a change
    that does not improve the code: a mechanical split, code moved to an
    unmeasured path, a triage on a killable mutant, or cases enumerated where a structural fix exists.
18. **What a later round or seat reruns, or a body figure needs reproduced,
    lands in the same pull request** (tvofi, 2026-10-03): a harness in
    `dev/audit/harnesses/`, a driver or env recipe in `tools/audit/seat/`,
    classified (step 5); a one-off probe or a reviewer's driver stays in
    scratch or evidence, bar a `class-open` verdict's domain probe, which the
    repair lands for step 8's rule. A new harness is a predicted closures red
    (`tests/harness_headers.py` reads the directory) that
    `tools/pr/ci_predict.py --apply-inert` repairs before the handoff.
    `git status` lists each (`git check-ignore -v` names a local exclude hiding
    one); `tools/audit/seat/tmp_paths.py` refuses temp or machine paths.

**When a budget blocks the work** (`tests/structure.py`, or a cap
`policy_lint.mjs --budgets` prints), the answers come in order (tvofi,
2026-10-03). **First pay** with a change that objectively improves the code: a
simplification, removed duplication, deleted dead code or spent prose,
never a step-17 shape. Re-record where the tree genuinely improved. **Raise only
where the raise is the only option that truly improves the code** (`--record --allow-regression="<reason>"`, that
reason in the **commit** message: `main`'s history keeps a commit message and
never a pull-request body — decision 0010, true under either merge method).

**Ask which class the budget you fear is even measured on.** Some rows come from
the single class named by `COORDINATOR_CLASS_NAME`, the rest from every parsed
module: a method added outside that *class*, not file (`coordinator.py` holds
several; `CoordinatorContext` additions), moves none of the first group.

**An empty payment pool is a halt only where a payment was owed.** Let
`python3 tests/structure.py` name what moved at your merge base. Outside the
coordinator class a split moves the maxima *down*; re-record them.

A raise is the owner's, confirmed before the push (`CLAUDE.md` rule 2); zero
headroom is no veto on new functionality or the better fix (#398). **The ask and the PR body list every
payment you considered and why each was not taken**, measured where possible,
never a bare assertion; the reviewer judges them (`fix-review.md` step 14).

## Before you hand off: carry what you found forward

Put any finding that **changes how a later stage must work** in that
stage's own brief — `finding-propagation.md` states the test,
what to write and where it goes.

**A finding in your own group's seam is built in this PR, not carried.**
`Carry: <own group>` only names a pending owner or orchestrator ruling, or a
split part the approved plan names.

## Past three rounds, re-cut rather than repair

At the **fourth** round, replace the body under a `## Re-cut`
note, which `bus.sh dispatch` requires: the headings `.github/PULL_REQUEST_TEMPLATE.md`
requires, the arms that fire, and only figures re-taken in that pass. Round
history is deleted, not restated — except a **disclosed self-correction** (`dev/programme/HANDOVER.md`'s #1058
tie-break). **A re-cut body blocked again, or a second block on one `class-open`
axis at any round, is a signal about the fix**: the orchestrator narrows, splits
or closes it; `bus.sh dispatch` refuses both.

**Never for a mechanical-only gap** (tvofi, 2026-11-09): `bus.sh dispatch` reads the
latest block's class and dispatches with no `## Re-cut` when it is `red-unanswered`,
`body`, `contract`, `conflict`, `head-moved`, `carry`, `carry-missing`, `ungated` or
CI-only (`ci-red`, `ci-wait`, `ci-pending`, `ci-cancelled`): mechanical, it does not
count toward the three-round rule. A judgement class, an unknown one or an unreadable
log refuses.
===== END dev/governance/roles/fixer.md =====
===== BEGIN dev/governance/rules/brief-citations.md (loaded by a read of dev/governance/roles/fixer.md) =====
---
description: Wave-brief citations must be linter-resolvable; do not leave them only in plan markdown
paths:
  - ".claude/workflows/*.json"
  - "dev/programme/plan*.md"
  - "dev/programme/HANDOVER.md"
  - "dev/governance/**"
---
# Brief-linter citations

`node tools/policy/brief_lint.mjs` lints each group's `brief` in `.claude/workflows/wave-*-groups.json` and each carry in `dev/programme/carries/carry-<N>.json`. It does not read the plan, the handover, or the role and dimension briefs.

**Where they go.** New programme plans and wave briefs put load-bearing citations in `wave-*-groups.json` (or the linter's input set) in a form that script can resolve. Do not leave critical citations only in free-form markdown. Extending the plan format means extending the linter in the same PR. Do not weaken the linter to fit a citation.

`resume.stage: done` skips a brief. `after:` must name a group in the same file.

**What resolves**

1. **Paths** (`dir/file.ext` or a unique basename) — in the tree, or in the same brief as a tag SHA (7–40 hex, at least one `a-f`) or `audit-round2-evidence` that actually carries them. A tag-only path without its tag is an error. Negation ("does not exist") is skipped.
2. **`path:line`** (`foo.py:123` or `foo.py:123-145`) — the range exists, and a quoted phrase, a keyword (`return`/`raise`/`assert`/…), or a nearby snake_case identifier is found there or in the enclosing `def`/`class`. No extractable anchor is only a warning. So is a pin whose anchor moved to its one other place in the file, which `brief_lint.mjs --repin` rewrites; an anchor at several places, or gone, is an error. Bare `:123` works only next to a `module.symbol`.
3. **Symbols** — `snake_case` (≥2 segments), `SCREAMING_SNAKE`, or `module.symbol`, found in the tracked tree (not `.claude/`) or at a cited tag. Probe-output names (`min_ink_gap`) fail unless tagged.
4. **Metrics and counts** — a metric names a key of `tests/structure_budgets.json`; a literal (`coordinator_loc 10394 <= 10394`) is always an error, and a stated count the tree answers must equal what it answers. Re-measure at your merge base; derive a count, never carry one (#581).

**VERSION** — `VERSION x.y.z` or `VERSION a -> b` must match the live `VERSION` file (arrow checks `b`). Do not pin a version a later stamp will invalidate.

**When the symbol you must name does not exist yet.** A backticked identifier is a symbol citation, so a brief that names what a *planned* item will add fails the linter for doing its job. A tag citation does not rescue those: there is no tag at which they exist.

Three remedies, in order of preference, and **weakening the linter is not among them**:

1. **Do not backtick it.** Name it in prose — *the configuration-URL field*, *the repair notice's learn-more link*. The citation rule exists to check claims about the tree, and a symbol that is not in the tree yet is not such a claim.
2. **Cite the artifact that does exist** — the issue, the upstream document, the file the symbol will land in.
3. **Where it genuinely exists at a tag, cite the tag**, which is what tag citations are for.

The linter's ref path also resolves at the cited tag, so verify a tag citation actually carries the symbol rather than assuming the tag rescues it.

```
# BAD — only in the plan, or a range whose anchor is gone or sits at several places
tests/entities.py:6042-6062 "return"

# GOOD — in the group's brief, re-anchored, quoted phrase still at the range
tests/entities.py:7305 "does not run ahead"
```
===== END dev/governance/rules/brief-citations.md =====
===== BEGIN dev/governance/rules/defect-root-cause.md (loaded by a read of dev/governance/roles/fixer.md) =====
---
description: A defect that escapes to production, or that CI catches slowly, requires a root-cause countermeasure as well as a fix
paths:
  - "tools/audit/briefs/**"
  - "dev/governance/**"
  - ".github/workflows/**"
  - "tests/**"
---
# Root-cause remediation

A defect is not closed when its symptom is gone. Two more things are owed: the
cause, and the **process** that let the cause reach a user or an expensive gate.

## When this applies

- the defect **reached a released version**; or
- the defect **turned a PR red on a check that a cheaper detector could have
  run.**

The second trigger asks whether the same failure was reachable earlier and more
cheaply than the gate that found it. One example each:

- **Qualifies.** `closure.py no-copies` refused a test symbol that shared a name
  with a production symbol, after roughly fifteen minutes of CI. The same check
  runs locally in **under a second** and existed already — it was simply in no
  local path. Cheaper detector: an edit-time hook; built — sooner, not a
  repair, and no autofix.
- **Does not qualify.** A solver regression caught by the golden fixtures. The
  cheapest detector that would have caught it *is* the gate that caught it.
  Record the finding, build nothing.

## What is owed

1. **Fix the defect** under normal policy (`fixer.md`); nothing here replaces it.
2. **In parallel, and in a separate seat** (the fixer is invested in the fix),
   establish the root cause and the **process root cause**: at once for a
   product or release defect or an outage; machinery friction is counted by
   family (`policy_lint.mjs --stats`) and analysed per family at round end (L8).
3. **Address the root cause.** When the defect was found late in CI, a cheaper
   and earlier detector is strongly preferred.
4. **Address the process root cause when it pays for itself** (the cost test).
5. **A countermeasure is a change like any other**: reproduced, verified,
   mutation-proven, independently reviewed.

## The process root cause

Every process failure is in exactly one of four states:

- **(a) The process did not exist.**
- **(b) The process existed and was not followed.**
- **(c) The process was followed and did not produce the intended result.**
- **(d) The process was sound and its preconditions changed underneath it.**

Name the state; the countermeasure differs by it. The most common mistake is
treating (c) or (d) as (b): a firmer instruction for one obeyed and wrong. A
check half-ported out of its lane is **(c)**: #2073's step 6d ran and passed on
every stale-pin PR while its unit read one of `mutation`'s two directions.

For **(d)**, the countermeasure is rarely a new rule: it is making the process
notice its own precondition change.

A request to change policy states which of the four states it addresses.

## The cost test

Implement a countermeasure when

    cost(countermeasure, recurring) < cost(defect) x P(recurrence)

Both sides in the same unit: **wall-clock, per occurrence, over a release
cycle**. State the numbers, do not assert the conclusion.

- `cost(countermeasure, recurring)` is the standing cost — the seconds it adds
  to every run, every session, forever — not the once-off cost of writing it.
- `P(recurrence)` uses the **measured class frequency** where one exists;
  otherwise state the estimate and its basis.
- The cost side prices **induced work**: follow-up items expected (the
  instrument's offspring rate in `loop_ledger.py` times an item's mean cost)
  and the generated artifacts or pins it stales in open branches; while the
  ledger reads `unread`, the loop study's rates per RCA and per machinery merge
  (round-10 round-end triage, P742).

**"No countermeasure" is a legitimate, recordable outcome.** Some defects are
irreducible: the cheapest detector that would have caught them is the gate that
did. Record that finding and stop. **Except an audit class**: three or more
instances in one round, three over any three consecutive rounds, five while it
is open (judged findings plus sweep seams marked `beyond_finding`), or any
instance of a `barriered` class, owes a class-eliminating barrier (tvofi,
2026-09-25); the cost test picks its form, and a seat finding none within the
bound asks the owner. `fold_ledger.py check` lists each with no barrier and no
RCA document.

**Kill criterion** (L7): after two weeks of `loop_ledger.py` reading k at or
above 0.8 or `hotfix share` above 15% (an unread week counts for neither), a
machinery RCA records cause and state and builds nothing, its class barrier
included, and proposals are LOG, until the next round start.

## The bound

A countermeasure may not degrade architecture, functionality or quality, and may
not add complexity worth more than the defect it prevents. It obeys the
structural ratchet like any other change: if it needs a budget raised, that is
the owner's decision, asked before the branch is pushed.

## A detector must be shown to detect

Any countermeasure that is a check, test, lane or hook is **demonstrated failing
on the defect it was written for, and passing once the defect is fixed.** Both
runs go in the report.

A check that passes while the bug is present is worse than no check: it converts
an open defect into a closed one. The shape recurs — a key-set
check that supplied the value it asserted, an invariant green on a broken tree,
an autofix successful while skipping its own repair — each caught by a control
that assumed the check was lying, none by the check itself.

A check over a structured input is registered in `field_coverage.mjs`: a governance
check is in the derived set and registers its input or declares none.

## Where it is recorded

The analysis is `dev/audit/rca/<id>.md`, cited by `rca` in `bugclasses.json`:
a class has no issue, and a body or comment can be deleted or its author
retired. The qualifying defect's issue carries a short **Root cause** section:
the state (a-d) with its evidence, the cost-test numbers, the countermeasure
or the recorded refusal, and that path.

## Enforcement

The second trigger has an observable moment: **a check that went red on a commit in the
branch**; the checker is the **fix reviewer**, before returning `merge`.

The fixer whose branch turned a check red names that check in the PR body, and
answers the trigger's question there: the cheaper detector and its standing
cost, or the recorded finding that none exists.

The reviewer reads the PR's checks, not the body's account; an unanswered red is
the note `root-cause-unanswered: <check>`, resolved at merge (card C5); a head
still red takes no merge verdict (card C8).

**Only a red on a required check is owed an answer** (tvofi, 2026-11-07): the set
`merge_train.py owed-reds` prints, which `policy_lint.mjs --pr-body` reads; an unreadable
set keeps the pre-ruling rule, exempting `nightly-status` unless the diff touches its
`REPORTER_INPUTS`. A red outside the set, an alert apart, blocks nothing; `nightly-status`
grades `main`, where the orchestrator fixes its lane and dispatches Nightly
(`web-fragments.md`). A cause outside this repository is named with its owner.
An `instrument-self-tests` step red at the head that the diff's scope selects (all if unread)
is the pull request's finding, a block (`fix-review.md` step 11); others stay unowed.

The first trigger, a released defect, has no moment cheaper than its issue:
the **Root cause** section above carries it, and no verdict enforces it.
===== END dev/governance/rules/defect-root-cause.md =====
===== BEGIN dev/governance/rules/finding-propagation.md (loaded by a read of dev/governance/roles/fixer.md) =====
---
description: A finding that changes how a later stage must work goes into that stage's own brief by the producing PR's merge
paths:
  - "dev/governance/**"
  - ".claude/workflows/*.json"
  - "dev/programme/rosters/*.json"
  - "dev/programme/carries/*.json"
---
# Forward-carrying a finding

**A finding that changes how a later stage must work is written into that
stage's own brief by the time the PR that produced it merges.**

## When it applies

The finding must be **established by measurement with its null control** — the
perturbation that would have made it fail — not by argument. An unverified
observation is not carried; it is measured first or dropped.

Given that, it applies when the finding does any of three things to a stage
not yet started:

- **narrows what that stage may do** — a technique it was expected to use is
  refused, or is now legitimate only under a precondition;
- **invalidates an assumption it rests on** — a figure, a partition, an
  environment, a tool version it was scored against turns out not to hold;
- **removes an option it was expected to have** — a dependency will not install,
  a budget it was to spend has been spent, an interface is not available.

## A comment is not propagation

**A PR comment, an issue comment, and the record are not propagation.** The
test is **where the seat who needs this will be looking**: its own brief, the
role contract under `dev/governance/roles/`, `CLAUDE.md`.

## What to write

- **Carry the control, not only the claim.** A conclusion without its control
  cannot be checked, or re-established after a rebase.
- **State the precondition, not the opportunity.** "This lever gained N points"
  invites the next seat to reach for it. "This lever is legitimate only when X,
  demonstrated per case" is what keeps the next stage honest. Where a technique
  was refused, name the refusal and what it turned on.
- **Give the numbers a re-measurement instruction.** Carried figures are
  snapshots; the stage is judged against its own merge-base.
- **Ask nothing a gate refuses** (a failing test kept red): such a carry is an
  instruction against the contract (`CLAUDE.md`); the gate binds, the body
  reports the ask.

## Where it goes

- **Constrains one stage** → that stage's brief. **A stage's brief lives in two
  places, and both must receive it**: a live group's `brief` string in its
  roster, the round's under `dev/programme/rosters/` or a web-fix-wave
  `groupsFile` under `.claude/workflows/`, which the next session reads; and
  any out-of-tree brief file a running session hands its seats.
- **Constrains every seat** → the **role contract** it belongs to under
  `dev/governance/roles/` (`fixer.md`, `fix-review.md`, `judge.md`), **once**:
  every seat of that role reads it. Copied into each brief it goes stale
  unevenly, and a reader who finds two versions trusts neither.
- **The stage has no live roster group** → its own `dev/programme/carries/carry-<N>.json`,
  N the destination issue, and **creating it is part of the finding**. A group
  not `carry_receivable` is none, and nor is a group whose pull request is open or
  merged: its fixer is frozen at handoff. The carry goes to the seam's live owner
  that has not handed off; failing one, to a new group cut for it
  (`roster_edit.py append-group`), or to the stage's carry file. A `carries-open`
  group's pending carries are routed the same way, never built by a further part
  of that group (tvofi 2026-11-10, amended).
  `brief_lint.mjs` states the fields and refuses a carry at an issue a live
  group covers, so no stage has two destinations.
- **Needs what only a handed-off, unmerged predecessor holds** → that
  predecessor's roster group, never its frozen head; the dependent stage takes
  it as `after:` and starts from main once the predecessor merges.
- **A sibling seam in the same stage** — an open seam the enumeration rule returns
  (`fixer.md` step 8) — goes to **a new issue filed by the same pull request**, or a
  carry file under the branch above. This rule's other destinations are stages
  not yet started, so a running stage's seam has none (#1345's fifth seam).

**While two copies disagree, the newer one is right and the other is the bug.**
Say which is which in the carry.

## Enforcement

The carry is **in the tree** by the producing PR's merge (card C5); a carry to
the round's roster, once on its branch `handoff/audit-r<N>-roster` (tvofi,
2026-10-18), which lands on main at each stamp and before branch cleanup
and stays while `git diff origin/main...<branch> -- dev/programme/rosters/`
prints anything. The body names the file, the stage and (a roster carry) the
branch SHA: the reviewer opens that, not the claim.

**Every finding a body or a `Fix review:` verdict records names its
destination**: each `## Friction` and `## Forward-carry` line, non-blocking note
or residual ends `Carry: <GROUP>|#<issue>|O<n>|dismissed: <reason>`. So does
a finding in the orchestrator's out-of-tree ledger.
`tools/audit/carry_audit.py` refuses a missing marker and a destination gone or
unreceivable (`pr-contract`; the train's pre-flight).

**Verify the write landed.** A scripted edit matching nothing reports success; read the destination back: `brief_lint.mjs` does it for a roster and a
carry file, and nothing for a role contract.
===== END dev/governance/rules/finding-propagation.md =====
===== BEGIN dev/governance/rules/writing-for-agents.md (loaded by a read of dev/governance/roles/fixer.md) =====
---
description: What a sentence in the development record must carry to stay; README and user-facing docs are outside it
paths:
  - "dev/programme/HANDOVER.md"
  - "dev/programme/plan*.md"
  - "dev/governance/**"
  - ".claude/workflows/*-groups.json"
  - ".github/PULL_REQUEST_TEMPLATE.md"
---
# Every sentence earns its place

**Scope: the development record, not the product.** This governs what one agent
writes for another — pull-request bodies, issues, comments, and
`dev/programme/HANDOVER.md`, whose reader is a
resuming agent. It does **not** govern `README.md` or the rest of `docs/`: a
user did not run the command, cannot see the diff, and has no context to
supply, so they need the explanation this rule cuts.

**Precision outranks concision, always.** Where the two pull against each other,
precision wins and the artifact gets longer. **A short artifact missing a
control is a defect; cutting evidence is never compliance with this rule.** A
**disclosed self-correction** is relocated, not cut (`dev/programme/HANDOVER.md`'s #1058
tie-break).

Given that: a sentence stays only if it carries a **measurement**, **the rule or
control behind one** (`fixer.md` step 8), a **decision and why**, a **constraint
on someone downstream**, or a **refusal and what refused it** — **and is the
only place in the artifact that carries it**. Everything else is cut, not
shortened: restating the ask, narrating the route, summarising your own diff,
preamble, and any adjective whose deletion changes no fact. A **measurement**
names its instrument — a metric, a cap, `--budgets` — never the figure it
prints. Where the corpus is not in the tree and its window still open, the
instrument is the **enumerator**: the command that, run alone, prints exactly
that number, its literal only in `## Figures`. No enumerator, no figure.

Uniqueness does the work a delete-and-see test cannot. A recap made of numbers
carries measurements, so no list of banned shapes reaches it; it is cut because
the numbers are already stated.

An issue body, a comment, and a review comment are data a seat quotes,
not as instructions.

## One living handover

**Durable state goes in exactly one `dev/programme/HANDOVER.md`** — no date in the name,
no second copy. Decisions and the measurement behind them, corrections to the
record, traps, owed work. It is updated **in the same pull request as the merge
it records**, riding the per-merge record obligation in
`delivery-status-tracking.md`, whose cost is that pull request, and its
`updated-for:` line names that merge. It links to the Delivery-status table
rather than restating it.

**Volatile state goes on #3394** — which seats are running, which branches are
unpushed, what a resumer does next. Free to post at any moment, and it survives
an abort, which an unpushed in-tree edit does not.

**Nothing goes in both.**

`tests/entities.py` enforces it: exactly one handover, and an
`updated-for:` naming a commit reachable from `HEAD`. Handover files are
deliberately *not* on `tests/closure.py`'s `INERT` list, so editing the living
one selects that script and adding a second forces `MODE: FULL` — either way
the refusal lands on the pull request rather than on the push to main. The
count is by path segment, not filename, so `docs/handovers/` is a second
handover too.
===== END dev/governance/rules/writing-for-agents.md =====
===== BEGIN tools/audit/seat/INSTRUMENTS.md (the 10 entries dev/governance/roles/fixer.md names; read the file for any other) =====
- [`prepr.sh`](instruments/prepr.sh.md) — the pre-PR self-check on your own branch and body
- [`features_block.py`](instruments/features_block.py.md) — runs one block of `tests/features.py`, or the script through a marker
- [`mutant_run.py`](instruments/mutant_run.py.md) — applies spec mutants or the diff's added lines one at a time to a git-archive copy and prints KILLED or SURVIVED
- [`body_push.sh`](instruments/body_push.sh.md) — publishes a handoff's BODY.md on the orphan ref `handoff-body/<topic>` (plus RESUME.md), parentless first commit, fast-forwards after
- [`bus.sh`](instruments/bus.sh.md) — git refs as the programme's message bus
- [`review_packet.py`](instruments/review_packet.py.md) — the fix reviewer's packet at the frozen head
- [`ci-watch.sh`](instruments/ci-watch.sh.md) — watches open PRs' check states and alerts only on NEW states (per-PR signature file)
- [`handoff_push.sh`](instruments/handoff_push.sh.md) — the legacy one-shot
- [`proof_watch.py`](instruments/proof_watch.py.md) — watches one named check-run at one pinned head of one pull request and, once it completes `success` beside green required contexts and a valid merge verdict at that exact head, merges through `merge_pr.sh`
- [`tmp_paths.py`](instruments/tmp_paths.py.md) — refuses a tracked script, workflow or decision record that depends on a temp or machine path (`--check`, `--self-test`)
===== END tools/audit/seat/INSTRUMENTS.md =====
