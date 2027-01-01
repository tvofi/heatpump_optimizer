## m3-1 tests/features_model.py#df30f322de
line 10126 (string, D6)
TEXT:
replay: an unpriced sample is None in the cost, and outside hours and promise

## m3-2 tests/features_model.py#94a7a8b2ca
line 11436 (string, D6)
TEXT:
the fit is refused by name on several groups; a probe is not, and one group is fitted as one zone

## m3-3 tools/policy/friction_issues.mjs#f0ecfda057
line 1124 (string, D6)
TEXT:
a histogram that does not print its own threshold is refused rather than compared against a number typed here

## m3-4 tools/policy/friction_issues.mjs#e04b142baa
line 1110 (string, D6)
TEXT:
a census that declares more keys than it prints is refused (a partial census is not a measurement of what it omits)

## m3-5 tools/policy/policy_lint.mjs#8cb531b22d
line 6289 (string, D6)
TEXT:
\nFIXTURE VACUOUS: namedDocsBudgetSource's production default is not undefined, so the wired check reads a budget nobody recorded.

## m3-6 tools/policy/policy_lint.mjs#eb79daeadc
line 8556 (string, D6)
TEXT:
HOOKS: ${rel} wires no hooks at all. A settings file with an empty \`hooks\` key reads exactly like one that works.

## m3-7 tests/features_model.py#5a1ae71a54
line 6035 (string, D6)
TEXT:
with room heat the scalar walk equals the batch walk, valved one and two zones, one sub-step and many

## m3-8 tools/policy/friction_issues.mjs#7ac8d53d1b
line 307 (string, D6)
TEXT:
this if the underlying friction is dealt with; leave it open if it is not.

## m3-9 tests/features_model.py#74d0fa6723
line 8538 (string, D6)
TEXT:
the part-load factor has the draw's shape on an empty band as on an open one, and is a float for a float

## m3-10 tools/policy/friction_issues.mjs#8d5e7b74c3
line 844 (string, D6)
TEXT:
null control: the same line WITH its summary parses (the refusals above fired on the missing evidence, not on the line)

## m3-11 tests/features_model.py#74d7f28b6d
line 3504 (string, D6)
TEXT:
availability is the enabled flag AND the mapped entity: unmapped is always, off is off, unknown and stale are their own reasons, cooling is unavailable; a disabled source wins over manual, manual over cooling; the defaults are enabled and not manual

## m3-12 tools/policy/policy_lint_mutants.mjs#6b2cfd49f2
line 285 (string, D6)
TEXT:
the anchor ${JSON.stringify(RECORD_ANCHOR.trim())} appears ${n} time(s) in ${ENTRY}, expected exactly 1; nothing was mutated

## m3-13 tests/features_model.py#c0fc17dadc
line 8199 (string, D6)
TEXT:
a summer solve with starts over the ceiling takes the evaluations, plan and objective it takes with no ceiling law, and more under the law throughout

## m3-14 tools/policy/figure_lint.mjs#f783a20b6a
line 559 (string, D6)
TEXT:
\`gh\` is runnable, so the flag inventory is real${gh.ok ? ` (${gh.version})` : ` -- ${gh.why}`}

## m3-15 tools/policy/policy_lint.mjs#ae0750037c
line 4222 (string, D6)
TEXT:
\nFIXTURE VACUOUS: outsideAdmission spawned for an App or Dependabot author, admitted an unreadable pull file, or did not pass --early --pull-json and the file\'s number

## m3-16 tests/features_model.py#4aea2cd8bc
line 6080 (string, D6)
TEXT:
coupling flux: phi of the pump's flow across the outlet's lead, capped at the tanks' equilibrium; none against a hotter wood tank or with no pump heat (cooling, off)

## m3-17 tests/features_model.py#2ef0a41448
line 2582 (string, D6)
TEXT:
R11-SEAM-REASON-TEXT-SPLICE: a refused system-identification press names its cause in the user's language

## m3-18 .claude/workflows/web-fix-wave.js#1fc2c2de7f
line 449 (string, D6)
TEXT:
${GH_READ} You are the reconciler. Before a single fixer runs, check that a wave roster still describes the world. You change NOTHING -- no commits, no pushes, no comments, no merges. Read only.

In ${repo}: git fetch origin --prune.

FIRST, PROVENANCE. Read the committed roster at ${groupsFile}. Its groups, in order, must be exactly: ${rosterNames.join(', ')}. If the file is missing, unparseable, or names a different set, return provenance_ok false and say which -- the orchestrator is running from briefs that are not the ones in the repository, and that is the failure this check exists to catch.

THEN, PER GROUP, ask origin rather than the roster:
  - the branch tip: git ls-remote --heads origin claude-web/<group lowercased>
  - the pull request: list_pull_requests with head "tvofi:claude-web/<group lowercased>" and state all -- its number, state, merged flag and head SHA
  - the newest review verdict: pull_request_read get_comments, looking for the most recent comment starting "Fix review:", and whether it post-dates the PR's current head

Compare each against the roster's own resume field and report a mismatch when:
  - resume.stage is 'done' but the PR is not merged, or there is no PR at all
  - resume.stage is 'merge' but there is no "Fix review: merge" comment at the CURRENT head (a verdict at an older head counts only when bash tools/pr/app_approve.sh --carry <verdict sha> <head> reports it carried, #1667 -- that is the whole reason this check exists)
  - resume.stage is 'review' but the PR is closed or merged, or its head SHA differs from resume.head_sha
  - resume.stage is 'fix' but the branch tip differs from resume.pushed_sha, or a PR is already open for it
  - a group has NO resume field but a branch or an open PR already exists for it -- that is work the roster does not know about, and starting a fixer would duplicate or clobber it

Report the observed values whether or not they match, so a human can audit the judgement rather than trust the verdict.

Return {provenance_ok, groups: [{group, stage, matches, expected, observed}], mismatches: [<group names>], summary}.

## m3-19 tools/policy/budget_raise_gate.py#9f8a3c3a24
line 1327 (string, D6)
TEXT:
mandate: a body that is not the grammar is refused as such, not as an unread mandate

## m3-20 tools/policy/policy_lint.mjs#4472da95f4
line 8238 (string, D6)
TEXT:
check \`${name}\` is red and \`## Red checks\` does not name it.${why} Name the failure and answer it: the cheaper detector and its standing cost, or the finding that none exists.

## m3-21 tests/features_model.py#c006d6ef6d
line 7692 (string, D6)
TEXT:
part-load derate floors delivered COP at 1.0, derates two-leg steps at space+dhw, and bounds carnot_cop

## m3-22 tools/policy/policy_lint.mjs#92cdd7c645
line 4640 (string, D6)
TEXT:
a rename is reported by its destination only, so moving a policy file out of the glob set would not fire the gate

## m3-23 tests/features_model.py#0ff5c7471d
line 11547 (string, D6)
TEXT:
... the first interval, one after a gap and one at the same instant lend no earlier dT and are not folded; one 2.1 h after a two-hour sample is, one 2.7 h after it is not

## m3-24 .claude/workflows/audit-find.js#2ff7c0eb92
line 607 (string, D6)
TEXT:
continue branch ${branch} from origin (this is a relaunch: the object below holds every entry that branch has; delete no file of it, and where a file you copy differs from the one there, keep the old one beside it as <name>.earlier)

## m3-25 tests/guard_pins.py#2b83832f26
line 19268 (string, D6)
TEXT:
sysid _slab_drift_bias_halfwidth handles zero centered variance without ZeroDivisionError (c3677ae5 CMP_BOUND)

## m3-26 tests/features_model.py#2bb24d0e2a
line 2303 (string, D6)
TEXT:
the battery view's buffer, hot-water and wood tanks each lose to the room the model gives that tank

## m3-27 tools/policy/policy_lint.mjs#e29dd0fc9f
line 8048 (string, D6)
TEXT:
dev/governance/config/outside_contributors.json is unreadable at the base, so whether this pull request carries an outside contribution is unknown; a carried one owes a `Contributor certification:` link.

## m3-28 tools/policy/friction_issues.mjs#6eb544a8c7
line 1116 (string, D6)
TEXT:
a key shared by two kinds is two census rows, which the summary counts: the census is whole, not partial

## m3-29 tools/policy/check-wave-script.mjs#f40ab054aa
line 2214 (string, D6)
TEXT:
and the register writer is told to write exactly that into dev/audit/config/rotation.json (from ${from ?? 'panels'})

## m3-30 .claude/workflows/audit-find.js#6857f4ce20
line 466 (string, D6)
TEXT:
Every item not examined, by the enumerator's own name for it, or by the enumerator's groups (a file, a class, a grid plane) where the items outnumber the cap; empty exactly when examined equals universe

