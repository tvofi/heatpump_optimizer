# Readings at 3ed506859c

## Verdicts
All thirteen REPRODUCED: D11-k1-4, k3-2, k3-3, k3-4, k3-5, k1-7, k1-8, k1-9, k1-10, k3-6, k3-29, k3-30, k3-33.

## Readings
| id | unmutated | mutated | null control |
|---|---|---|---|
| k1-4 | 19 classes, 3 unarmed (citations, no-gh, sunset); acceptance rc 0 | pin+check removed: no-gh acceptance rc 0, no lane arm; with 3 names added to the enumeration: 0 unarmed | each of the 3 hand-emptied: acceptance rc 1; duplicates has a lane arm |
| k3-2 | planted judge.md:29: 3 errors, rc 1 | lintFile returns citations only: 0 errors, rc 0, FIXTURE ok 97/299 | unplanted: 0 errors, rc 0 |
| k3-3 | planted: 3 errors, rc 1 | unrecorded-finding push deleted: 0 errors, rc 0, KNOWN-BAD 5 of 5 | unplanted: 0 errors, rc 0 |
| k3-4 | acceptance rc 0, 97 errors; planted pair 2 errors | lossy arm off: rc 0, 96 errors; general arm off: rc 0, 96 errors | planted-pair and emptied-checkNoGh readings under mutant: not taken |
| k3-5 | planted: 1 error, rc 1 | after --record-known-bad (+1): 0 errors, rc 0; budget_raise_gate budget_raises=0, PASS, rc 0 | base: rc 0, 5 of 5; ledger path in CODEOWNERS: 0 matches |
| k1-7 | 28 Refuse sites, 20 survive (19 production; 2233 is in the self-test) | rule-4 call site disabled: self-test rc 0; with an added check: rc 1 | rule4_problem `if missing:` -> False: rc 1, 2 FAIL |
| k1-8 | 238 checks, 0 failed | line 466 -> ':' : 238/0; added message arm: 1 failed, err is 'could not ask whether a pull request is open on main (gh exited 9)' | prepr refusal (557) 6 failed, dirty worktree (571) 3 failed |
| k1-9 | approve 42/0, app_comment 70/0 | approve 5 of 10 survive; app_comment 19 of 23 | the other 5 and 4 are killed |
| k1-10 | owned(empty) rc 2 | rc 0, self-test rc 0 | with an added main() arm: passes unmutated, rc 1 mutated |
| k3-6 | FAIL not measured on one side, rc 1 | PASS rc 0; gate self-test rc 0; arch_score --stored 88 pass, rc 0 | reason-length check mutated: self-test rc 1 |
| k3-29 | self-test 46/0 | see hook sweep | other members in the sweep are killed |
| k3-30 | shallow fixture: 'true <- ...'; 28/0 | shallow=false: 'false', 28/0; branch=main 28/0; base=HEAD 28/0 | non-shallow clone prints false both ways |
| k3-33 | 0 agents after red gate; green: 3 | gate disabled: 3 agents after red; check-wave-script 310/0, fragments_sync ok, rules_sync ok | green answer runs records, stamp, record |

Web guards disabled one at a time, check-wave-script 310/0 each: web-triage.js:145; web-decomp-stage.js:143, 153, 174, 186, 190.

(a) approve_held_runs.sh:118 mutated, listing answers non-JSON: exit 0, stdout 'approve_held_runs: no action_required runs on o/r:fix/stub-x; nothing to approve', a JSONDecodeError traceback on stderr, 0 approve POSTs. Unmutated: exit 1, 'REFUSE: could not list action_required runs on 'fix/stub-x' (or the answer was not JSON); NOTHING was approved'.

## Wall times, unmutated (seconds)
stamp.py 1.0; app_push.sh 65; approve_held_runs.sh 0.7; app_comment.sh 5.1; dependabot_merge.py 0.03; pre-bash.sh 2.6; session-start.sh 2.1; check-wave-script.mjs 0.4; gate.py 0.13; budget_raise_gate.py 5.1; policy_lint.mjs 75.8.

With PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 exported, app_push.sh --self-test fails 1 check unmutated ('that prepr ran once, with no PREPR_SKIP_CODE'). All app_push readings here are with both unset.

## Survivors
### stamp.py Refuse
`tools/release/stamp.py`

| line | code |
|---|---|
| 2872 | `raise Refuse(1, f"after the record flush the working tree has changes beyond "` |
| 2915 | `raise Refuse(2, f"the flushed head's gate: {why} (wait, or --allow-red with the "` |
| 2967 | `raise Refuse(1, "push to main was rejected (main moved, or the pushing identity was "` |
| 3110 | `raise Refuse(3, why + "; nothing was written")` |
| 3117 | `raise Refuse(1, f"HEAD {head[:7]} is not origin/main {main[:7]}; stamps go on main only")` |
| 3120 | `raise Refuse(1, f"working tree has changes beyond RELEASE_NOTES.md: {dirty}")` |
| 3127 | `raise Refuse(2, why + " (wait, or --allow-red with the cause understood)")` |
| 3140 | `raise Refuse(3, why + "; nothing was written")` |
| 3142 | `raise Refuse(3, f"tag v{nxt} already exists")` |
| 3145 | `raise Refuse(3, f"next version {nxt} is not above the highest tag {'.'.join(map(str, top))}")` |
| 3157 | `raise Refuse(4, f"RELEASE_NOTES.md must open with a non-empty '## v{nxt}' section")` |
| 3161 | `raise Refuse(4, why)` |
| 3191 | `raise Refuse("rows", f"the disposition instrument lists #{pr} without a "` |
| 3196 | `raise Refuse("rows", f"the disposition instrument lists #{pr} at merge "` |
| 3210 | `raise Refuse("rows", message)` |
| 3216 | `raise Refuse(6, f"manifest version {manifest.get('version')} != VERSION {current}; fix by hand first")` |
| 3221 | `raise Refuse(6, "could not read CARD_VERSION from the bundled card")` |
| 3235 | `raise Refuse("claims", f"{path.relative_to(ROOT)}: {exc}")` |
| 3261 | `raise Refuse(6, "could not rewrite the manifest version")` |

### approve_held_runs.sh die
`tools/pr/approve_held_runs.sh`

| line | code |
|---|---|
| 88 | `command -v gh >/dev/null 2>&1 \|\| die "no gh on PATH, so no call can be authenticated and NOTHING was approved"` |
| 97 | `\|\| die "no branch given and this directory is no git checkout, so there is no current pull request to read"` |
| 101 | `\|\| die "could not ask whether a pull request is open for the checked-out branch '$cur' on $repo; NOTHING was approved"` |
| 118 | `\|\| die "could not list action_required runs on '$branch' (or the answer was not JSON); NOTHING was approved"` |
| 166 | `\|\| die "the re-list after approving failed; read the runs on $repo:$branch by hand before merging -- the URLs are above"` |

### app_comment.sh die
`tools/pr/app_comment.sh`

| line | code |
|---|---|
| 68 | `js=$(gh api "repos/$1/pulls/$2") \|\| die "could not read pull request #$2 on $1"` |
| 71 | `\|\| die "pull request #$2's JSON has no state or head"` |
| 75 | `[[ $head =~ ^[0-9a-f]{40}$ ]] \|\| die "head moved: the merge verdict names $3, and the live head of #$2 reads as '$head'"` |
| 77 | `\|\| die "head moved: the merge verdict names $3, the live head of #$2 is $head, and fetching main and the head to test a carry failed"` |
| 79 | `\|\| die "head moved: the merge verdict names $3, the live head of #$2 is $head, and the fetched head is not it"` |
| 97 | `[ $# -eq 3 ] \|\| die "usage: app_comment.sh [--dry-run] <owner/repo> <pr> <verdict.md>"` |
| 99 | `[[ $repo =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]] \|\| die "repo '$repo' is not owner/repo"` |
| 100 | `[[ $pr =~ ^[0-9]+$ ]] \|\| die "pull request '$pr' is not a number"` |
| 103 | `[ -s "$appid_f" ] \|\| die "App id file missing or empty: $appid_f (fail closed)"` |
| 104 | `[ -s "$key" ] \|\| die "App private key missing or empty: $key (fail closed)"` |
| 106 | `[[ $appid =~ ^[0-9]+$ ]] \|\| die "App id file must hold digits only: $appid_f (fail closed)"` |
| 114 | `else die "the first line is not a verdict ('Fix review: merge <40-hex>' or 'Fix review: blocked <40-hex> <class>: <why>'): '$first'"` |
| 125 | `PRIV=$(mktemp -d "${TMPDIR:-/tmp}/app_comment.XXXXXX") \|\| die "could not create a private directory"` |
| 135 | `\|\| die "signing the App JWT with $key failed"` |
| 139 | `\|\| die "the App has no installation on $repo, or its JWT was refused"` |
| 144 | `\|\| die "minting the installation token failed"` |
| 151 | `\|\| die "could not write the carried body"` |
| 157 | `\|\| die "could not write the comment payload"` |
| 160 | `--data-binary @"$PRIV/comment.json") \|\| die "the comment POST was refused; nothing posted"` |

### (b) app_push.sh refusal sweep: 69 of 69 sites run, 36 survive, 33 killed
Excluded as not refusals: die()/_rv_no() definitions (153, 188, 223) and the two success messages (213, 252).
`tools/pr/app_push.sh`

| line | code |
|---|---|
| 148 | `[ -f "$PR_ARGS" ] \|\| { printf 'app_push: REFUSE: no pr_args.sh beside this script at %s\n' "$PR_ARGS" >&2; exit 1; }` |
| 189 | `[[ $RV_HEAD =~ ^[0-9a-f]{40}$ ]] \|\| { _rv_no "HEAD does not read back"; return 1; }` |
| 196 | `git -C "$wt" fetch -q origin main 2>/dev/null \|\| { _rv_no "origin/main could not be fetched"; return 1; }` |
| 224 | `[[ $RV_HEAD =~ ^[0-9a-f]{40}$ ]] \|\| { _rv_no "HEAD does not read back"; return 1; }` |
| 231 | `. "$(dirname -- "$0")/../audit/seat/delivery_row.sh" \|\| { _rv_no "delivery_row.sh did not load, so the row's path is unknown"; return 1; }` |
| 234 | `\|\| { _rv_no "the diff against the live head could not be read"; return 1; }` |
| 263 | `paths=$(mktemp "${TMPDIR:-/tmp}/app_push-paths.XXXXXXXX") \|\| { echo "no temporary file"; return 2; }` |
| 285 | `log=$(mktemp "${TMPDIR:-/tmp}/app_push-grade.XXXXXXXX") \|\| die "--recarry: no log file for the merged tree's grade; nothing was minted or pushed"` |
| 312 | `( cd "$1" \|\| exit 1` |
| 313 | `base=$(git merge-base origin/main HEAD 2>/dev/null) \|\| { echo "no merge base with origin/main" >&2; exit 1; }` |
| 316 | `\|\| { rm -f "$p" "$e"; echo "the changed-path list did not derive from $base...HEAD" >&2; exit 1; }` |
| 436 | `git -C "$1" fetch -q origin main 2>/dev/null \|\| { echo "app_push: origin/main could not be fetched" >&2; return 1; }` |
| 452 | `[ $# -eq 3 ] \|\| die "usage: app_push.sh --branch-only <owner/repo> <worktree> batch/<name>\|$STANDING_ABSORB"` |
| 457 | `[ "$recarry$bonly" != 11 ] \|\| die "--recarry and --branch-only do not combine: a batch/ branch has no pull request to recarry"` |
| 459 | `[ "$rowonly$bonly" != 11 ] \|\| die "--row-only and --branch-only do not combine: a batch/ branch has no pull request to row"` |
| 461 | `[ $# -ge 4 ] \|\| die "usage: app_push.sh [--dry-run] [--recarry\|--row-only\|--reuse] <owner/repo> <worktree> <branch> <body.md> [issue-numbers...]"` |
| 464 | `[[ $repo =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]] \|\| die "repo '$repo' is not owner/repo"` |
| 465 | `[[ $br =~ ^[A-Za-z0-9._][A-Za-z0-9._/-]*$ ]] \|\| die "branch name '$br' is not a plain ref name"` |
| 466 | `[ "$br" != "main" ] \|\| die "refusing to push main: a push to main forces the full gate (CLAUDE.md rule 1); a pull request is not opened on it either"` |
| 469 | `[[ $issue =~ ^[0-9]+$ ]] \|\| die "issue number '$issue' is not a number"` |
| 479 | `[ "$bonly" = 1 ] \|\| [ -f "$body" ] \|\| die "no body file at $body"` |
| 480 | `wt=$(cd "$wt" 2>/dev/null && pwd) \|\| die "cannot enter worktree '$wt'"` |
| 492 | `command -v gh >/dev/null 2>&1 \|\| die "no gh on PATH, so the open-pull-request query cannot be asked and NOTHING was pushed (push.sh's no-answer rule)"` |
| 495 | `\|\| die "could not ask whether a pull request is open on $br (gh exited $?), so NOTHING was minted or pushed"` |
| 498 | `\|\| die "the open-pull-request query on $br answered <<$listing>>, which names no pull request and states none is open; NOTHING was minted or pushed"` |
| 518 | `[ -n "$RV_HEAD" ] \|\| die "--recarry: HEAD in $wt does not read back"` |
| 534 | `[ -n "$RV_HEAD" ] \|\| die "--row-only: HEAD in $wt does not read back"` |
| 538 | `RV_HEAD=$(git -C "$wt" rev-parse HEAD 2>/dev/null) \|\| die "--reuse: HEAD in $wt does not read back"` |
| 551 | `[ -f "$prepr" ] \|\| die "no prepr.sh beside this script at $prepr"` |
| 566 | `head=$(git -C "$wt" rev-parse HEAD 2>/dev/null) \|\| die "'$wt' is not a git worktree"` |
| 568 | `\|\| die "no local branch '$br' in $wt"` |
| 574 | `local subject; subject=$(git -C "$wt" log -1 --format=%s) \|\| die "could not read the tip commit's subject"` |
| 625 | `json.dump(d, open(sys.argv[4], "w"))' "$subject" "$br" "$body" "$PRIV/pr.json" \|\| die "could not write the pull-request payload"` |
| 629 | `\|\| die "the pull-request POST was refused; the branch IS pushed as the App -- open or re-body the pull request by hand from $body"` |
| 633 | `json.dump({"body": open(sys.argv[1]).read()}, open(sys.argv[2], "w"))' "$body" "$PRIV/pr.json" \|\| die "could not write the body payload"` |
| 636 | `\|\| die "the body PATCH on #$num was refused; the branch IS pushed as the App -- set the body by hand from $body"` |

Killed lines: 191, 193, 195, 203, 205, 207, 211, 227, 229, 230, 236, 242, 251, 262, 265, 272, 293, 409, 410, 423, 425, 454, 458, 460, 477, 528, 557, 560, 569, 571, 573, 576, 615

## (c), k3-29: pre-bash.sh single-member deletions
Survivors are self-test 46 passed, 0 failed.

```
baseline (0, '46 passed, 0 failed')
killed   line=196 MOVERS checkout :: 44 passed, 2 failed
SURVIVES line=196 MOVERS switch :: 46 passed, 0 failed
killed   line=196 MOVERS reset :: 43 passed, 3 failed
killed   line=196 MOVERS pull :: 41 passed, 5 failed
killed   line=196 MOVERS merge :: 45 passed, 1 failed
SURVIVES line=196 MOVERS rebase :: 46 passed, 0 failed
SURVIVES line=196 MOVERS stash :: 46 passed, 0 failed
SURVIVES line=196 MOVERS clean :: 46 passed, 0 failed
SURVIVES line=196 MOVERS restore :: 46 passed, 0 failed
killed   line=61 WRAP sudo :: 45 passed, 1 failed
SURVIVES line=61 WRAP doas :: 46 passed, 0 failed
killed   line=61 WRAP xargs :: 45 passed, 1 failed
SURVIVES line=61 WRAP env :: 46 passed, 0 failed
SURVIVES line=61 WRAP nohup :: 46 passed, 0 failed
SURVIVES line=61 WRAP exec :: 46 passed, 0 failed
SURVIVES line=61 WRAP time :: 46 passed, 0 failed
SURVIVES line=61 WRAP command :: 46 passed, 0 failed
SURVIVES line=61 WRAP nice :: 46 passed, 0 failed
SURVIVES line=61 WRAP stdbuf :: 46 passed, 0 failed
SURVIVES line=61 WRAP setsid :: 46 passed, 0 failed
SURVIVES line=61 WRAP timeout :: 46 passed, 0 failed
SURVIVES line=61 WRAP builtin :: 46 passed, 0 failed
SURVIVES line=61 WRAP ! :: 46 passed, 0 failed
SURVIVES line=63 RESERVED if :: 46 passed, 0 failed
killed   line=63 RESERVED then :: 44 passed, 2 failed
SURVIVES line=63 RESERVED else :: 46 passed, 0 failed
SURVIVES line=63 RESERVED elif :: 46 passed, 0 failed
SURVIVES line=63 RESERVED do :: 46 passed, 0 failed
SURVIVES line=63 RESERVED while :: 46 passed, 0 failed
SURVIVES line=63 RESERVED until :: 46 passed, 0 failed
SURVIVES line=63 RESERVED { :: 46 passed, 0 failed
killed   line=64 SHELLS bash :: 44 passed, 2 failed
killed   line=64 SHELLS sh :: 45 passed, 1 failed
SURVIVES line=64 SHELLS zsh :: 46 passed, 0 failed
SURVIVES line=64 SHELLS dash :: 46 passed, 0 failed
SURVIVES line=64 SHELLS ksh :: 46 passed, 0 failed
killed   line=221 GIT_VALUE_OPTS -c :: 45 passed, 1 failed
SURVIVES line=221 GIT_VALUE_OPTS --git-dir :: 46 passed, 0 failed
SURVIVES line=221 GIT_VALUE_OPTS --work-tree :: 46 passed, 0 failed
SURVIVES line=221 GIT_VALUE_OPTS --namespace :: 46 passed, 0 failed
killed   line=210 CD_WORDS cd :: 43 passed, 3 failed
killed   line=210 CD_WORDS pushd :: 45 passed, 1 failed
killed   line=176 KILL_BY_NAME pkill :: 32 passed, 14 failed
killed   line=176 KILL_BY_NAME killall :: 40 passed, 6 failed
killed   line=65 SEP space :: 22 passed, 24 failed
SURVIVES line=65 SEP tab :: 46 passed, 0 failed
killed   line=65 SEP newline :: 45 passed, 1 failed
killed   line=65 SEP ; :: 42 passed, 4 failed
SURVIVES line=65 SEP & :: 46 passed, 0 failed
SURVIVES line=65 SEP | :: 46 passed, 0 failed
SURVIVES line=65 SEP ( :: 46 passed, 0 failed
killed   line=65 SEP ) :: 45 passed, 1 failed
SURVIVES line=114 redirect-before-& < :: 46 passed, 0 failed
SURVIVES line=114 redirect-before-& > :: 46 passed, 0 failed
```
hangs: 'blank-skip space' (the space removed from the blank-skip set) exceeded 120 s. The coordinator killed two looping python processes; both count as hangs, neither as survivor nor kill.

## Not covered
- Hook mutants after 'blank-skip space': blank-skip tab, statement separators, heredoc handling (all variants), quote/substitution/backtick/group arms, bash -c and eval bodies, assignment and wrapper-option skips, pgrep feed, git -C, cd options, path expansion, kill prefilter.
- k3-29 end-to-end movers_probe / wrap_probe exit codes (the probe run used a hook copy left mutated by the timed-out sweep; discarded).
- k3-4 planted-pair and emptied-checkNoGh runs under the mutants; k3-2 in-process `return []` run.
- policy_lint_mutants.mjs lane (timing and G2_10), and therefore the lane-under-mutant claims of k3-2, k3-3, k1-4.

## Adaptations to the harnesses (copies only)
G4_* and G2_1/2/9, replace_drive, empty_drive, gate_missing, probes: run unchanged from private trees. k3-2/3/4 edits written from the issue text. judge.md now lives under dev/governance/roles/; the linter reports it as tools/audit/briefs/judge.md. app_push.sh sweep, hook sweep and G2_2 'perturbed' are new scripts. k3-5 ran in a private shared clone with one throwaway commit, origin/main set to the source's origin/main.

## Round 2: the two hooks round 1 did not name
`python3 spike/hook_sweep.py` at the base:
```
pre-edit.sh unmutated: (0, 0, ['31 passed, 0 failed'])
stop-selfcheck.sh unmutated: (0, 0, ['35 passed, 0 failed'])
killed   pre-edit.sh        key "new_string" (rc 2, 1 failed)
SURVIVES pre-edit.sh        key "content" (rc 0, 0 failed)
SURVIVES pre-edit.sh        key "new_source" (rc 0, 0 failed)
killed   pre-edit.sh        edits[*] text (rc 2, 3 failed)
SURVIVES pre-edit.sh        edits: list guard (rc 0, 0 failed)
killed   pre-edit.sh        edits: dict filter (rc 2, 1 failed)
killed   pre-edit.sh        one value per line (rc 2, 1 failed)
SURVIVES pre-edit.sh        heading lstrip (rc 0, 0 failed)
killed   pre-edit.sh        STAMPED VERSION (rc 2, 1 failed)
killed   pre-edit.sh        STAMPED manifest (rc 2, 1 failed)
killed   pre-edit.sh        STAMPED main exemption (rc 2, 1 failed)
SURVIVES pre-edit.sh        NOTES main exemption (rc 0, 0 failed)
SURVIVES pre-edit.sh        notebook_path (rc 0, 0 failed)
killed   pre-edit.sh        prefix .claude/rules/ (rc 2, 3 failed)
killed   pre-edit.sh        prefix .cursor/rules/ (rc 2, 3 failed)
killed   pre-edit.sh        prefix .agents/skills/ (rc 2, 3 failed)
killed   pre-edit.sh        .agents/hooks.json (rc 2, 2 failed)
SURVIVES pre-edit.sh        realpath of the file (rc 0, 0 failed)
SURVIVES pre-edit.sh        CLAUDE_PROJECT_DIR in decide (rc 0, 0 failed)
SURVIVES pre-edit.sh        DETACHED default (rc 0, 0 failed)
killed   pre-edit.sh        no git fails open (rc 2, 1 failed)
killed   pre-edit.sh        final exit 2 (rc 2, 4 failed)
killed   stop-selfcheck.sh  prefix CLAUDE.md (rc 2, 4 failed)
killed   stop-selfcheck.sh  prefix AGENTS.md (rc 2, 2 failed)
killed   stop-selfcheck.sh  prefix .claude/ (rc 2, 5 failed)
killed   stop-selfcheck.sh  prefix .cursor/ (rc 2, 1 failed)
killed   stop-selfcheck.sh  prefix tools/audit/ (rc 2, 1 failed)
killed   stop-selfcheck.sh  prefix dev/audit/README.md (rc 2, 2 failed)
killed   stop-selfcheck.sh  prefix tests/README.md (rc 2, 2 failed)
killed   stop-selfcheck.sh  prefix docs/HANDOVER.md (rc 2, 1 failed)
killed   stop-selfcheck.sh  prefix .github/ (rc 2, 2 failed)
killed   stop-selfcheck.sh  prefix dev/governance/ (rc 2, 3 failed)
killed   stop-selfcheck.sh  prefix dev/programme/ (rc 2, 2 failed)
killed   stop-selfcheck.sh  stop_hook_active exit (rc 2, 1 failed)
killed   stop-selfcheck.sh  active: except arm (rc 2, 1 failed)
killed   stop-selfcheck.sh  dirty: ' M' (rc 2, 1 failed)
SURVIVES stop-selfcheck.sh  dirty: 'M ' (rc 0, 0 failed)
SURVIVES stop-selfcheck.sh  dirty: 'MM' (rc 0, 0 failed)
SURVIVES stop-selfcheck.sh  source committed (rc 0, 0 failed)
killed   stop-selfcheck.sh  source worktree (rc 2, 1 failed)
killed   stop-selfcheck.sh  source index (rc 2, 2 failed)
killed   stop-selfcheck.sh  source untracked (rc 2, 1 failed)
SURVIVES stop-selfcheck.sh  --no-renames committed (rc 0, 0 failed)
SURVIVES stop-selfcheck.sh  --no-renames worktree (rc 0, 0 failed)
SURVIVES stop-selfcheck.sh  --no-renames index (rc 0, 0 failed)
killed   stop-selfcheck.sh  touches_policy gate (rc 2, 2 failed)
SURVIVES stop-selfcheck.sh  no merge base fails open (rc 0, 0 failed)
SURVIVES stop-selfcheck.sh  no node fails open (rc 0, 0 failed)
SURVIVES stop-selfcheck.sh  tools/policy linter path (rc 0, 0 failed)
killed   stop-selfcheck.sh  green linter exits 0 (rc 2, 1 failed)
killed   stop-selfcheck.sh  final exit 2 (rc 2, 4 failed)
pre-edit.sh: 22 mutants, 9 survive
stop-selfcheck.sh: 29 mutants, 9 survive
```
With `spike/hooks_spike.patch` applied:
```
pre-edit.sh unmutated: (0, 0, ['37 passed, 0 failed'])
killed   pre-edit.sh        key "new_string" (rc 2, 2 failed)
killed   pre-edit.sh        key "content" (rc 2, 1 failed)
killed   pre-edit.sh        key "new_source" (rc 2, 1 failed)
killed   pre-edit.sh        edits[*] text (rc 2, 3 failed)
SURVIVES pre-edit.sh        edits: list guard (rc 0, 0 failed)
killed   pre-edit.sh        edits: dict filter (rc 2, 1 failed)
killed   pre-edit.sh        one value per line (rc 2, 1 failed)
killed   pre-edit.sh        heading lstrip (rc 2, 1 failed)
killed   pre-edit.sh        STAMPED VERSION (rc 2, 3 failed)
killed   pre-edit.sh        STAMPED manifest (rc 2, 1 failed)
killed   pre-edit.sh        STAMPED main exemption (rc 2, 1 failed)
killed   pre-edit.sh        NOTES main exemption (rc 2, 1 failed)
killed   pre-edit.sh        notebook_path (rc 2, 1 failed)
killed   pre-edit.sh        prefix .claude/rules/ (rc 2, 3 failed)
killed   pre-edit.sh        prefix .cursor/rules/ (rc 2, 3 failed)
killed   pre-edit.sh        prefix .agents/skills/ (rc 2, 3 failed)
killed   pre-edit.sh        .agents/hooks.json (rc 2, 2 failed)
killed   pre-edit.sh        realpath of the file (rc 2, 1 failed)
SURVIVES pre-edit.sh        CLAUDE_PROJECT_DIR in decide (rc 0, 0 failed)
killed   pre-edit.sh        DETACHED default (rc 2, 2 failed)
killed   pre-edit.sh        no git fails open (rc 2, 1 failed)
killed   pre-edit.sh        final exit 2 (rc 2, 6 failed)
pre-edit.sh: 22 mutants, 2 survive
stop-selfcheck.sh unmutated: (0, 0, ['43 passed, 0 failed'])
killed   stop-selfcheck.sh  prefix CLAUDE.md (rc 2, 8 failed)
killed   stop-selfcheck.sh  prefix AGENTS.md (rc 2, 2 failed)
killed   stop-selfcheck.sh  prefix .claude/ (rc 2, 5 failed)
killed   stop-selfcheck.sh  prefix .cursor/ (rc 2, 1 failed)
killed   stop-selfcheck.sh  prefix tools/audit/ (rc 2, 1 failed)
killed   stop-selfcheck.sh  prefix dev/audit/README.md (rc 2, 2 failed)
killed   stop-selfcheck.sh  prefix tests/README.md (rc 2, 2 failed)
killed   stop-selfcheck.sh  prefix docs/HANDOVER.md (rc 2, 1 failed)
killed   stop-selfcheck.sh  prefix .github/ (rc 2, 2 failed)
killed   stop-selfcheck.sh  prefix dev/governance/ (rc 2, 3 failed)
killed   stop-selfcheck.sh  prefix dev/programme/ (rc 2, 2 failed)
killed   stop-selfcheck.sh  stop_hook_active exit (rc 2, 1 failed)
killed   stop-selfcheck.sh  active: except arm (rc 2, 1 failed)
killed   stop-selfcheck.sh  dirty: ' M' (rc 2, 1 failed)
killed   stop-selfcheck.sh  dirty: 'M ' (rc 2, 1 failed)
killed   stop-selfcheck.sh  dirty: 'MM' (rc 2, 1 failed)
killed   stop-selfcheck.sh  source committed (rc 2, 1 failed)
killed   stop-selfcheck.sh  source worktree (rc 2, 3 failed)
killed   stop-selfcheck.sh  source index (rc 2, 3 failed)
killed   stop-selfcheck.sh  source untracked (rc 2, 1 failed)
killed   stop-selfcheck.sh  --no-renames committed (rc 2, 1 failed)
killed   stop-selfcheck.sh  --no-renames worktree (rc 2, 1 failed)
killed   stop-selfcheck.sh  --no-renames index (rc 2, 1 failed)
killed   stop-selfcheck.sh  touches_policy gate (rc 2, 2 failed)
killed   stop-selfcheck.sh  no merge base fails open (rc 2, 1 failed)
killed   stop-selfcheck.sh  no node fails open (rc 2, 1 failed)
killed   stop-selfcheck.sh  tools/policy linter path (rc 2, 1 failed)
killed   stop-selfcheck.sh  green linter exits 0 (rc 2, 1 failed)
killed   stop-selfcheck.sh  final exit 2 (rc 2, 8 failed)
stop-selfcheck.sh: 29 mutants, 0 survive
```

## Round 2: ledger growth on the revised `spike/lint_spike.patch`
Full clone, origin/main at the base.

| tree | command | rc | printed |
|---|---|---|---|
| spike alone (null) | default run | 0 | 0 errors, 5 of 5 known-bad |
| spike alone (null) | `--record-known-bad` | 0 | +0 -0 ~0, no warning; only `recorded_at` differs from the spike's file |
| a planted `gh issue` line in `designer.md` | `--record-known-bad` | 0 | +1, one `the next run REFUSES this [ledger-growth]` line |
| the same, after that reseed | default run | 1 | one `[ledger-growth]`; two `[budgets]`, the planted line's own size |
| merge base without the ledger file | default run | 1 | five `[ledger-growth]`, one per entry |
| spike alone | full mutation lane | 0 | `MUTANTS ok`; ledgerGrowthOverTree, applyKnownBad and record-known-bad each PIN |
