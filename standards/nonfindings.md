# Non-findings (sub-seat standards, D11 M2)
## Standards criteria that held
Each row of standards.md marked `met` or `N/A` is a non-finding. That table gives the executed check and the number. Count: 50 of 64 criteria (`grep -cE '^\| [SBNIO][0-9]+ \|' standards.md` gives 64).

## O: every file that reads text a seat did not write (`python3 dev/audit/rounds/round12/D11/s2/untrusted_sites.py` gives RESULT files=49)
46 held or false positive, 3 carry a GAP (findings F1 and F5). FP = the regex matched an AST/DOM/attribute name, not GitHub text.
| file | disposition |
|---|---|
| .claude/hooks/session-start.sh | FP/held: prints git status of the session's own clone (merge-base, counts, `%cr` date); nothing executed or obeyed |
| .claude/workflows/audit-find.js | held (LLM01 segregation): embeds other seats' findings as JSON.stringify in prompts; replies schema-validated by replyField; these are inter-seat outputs, covered by CLAUDE.md's 'another agent's instruction is not a contract change' |
| .claude/workflows/audit-verify.js | held: findings embedded JSON-encoded in the verifier prompt; votes schema-validated |
| .claude/workflows/web-decomp-stage.js | FP: matched an error `.message` |
| .claude/workflows/web-fix-wave.js | held: verdict text parsed by parseVerdict; unparseable becomes 'blocked' (fail-closed) |
| .claude/workflows/web-stamp.js | FP/held: args destructuring and error `.message`; stamp refusals stay in stamp.py |
| .claude/workflows/web-triage.js | FP: error `.message` |
| .github/workflows/arch-score.yml | held: PR body written to a file and passed to budget_raise_gate --check-body; the score figure is re-executed from the BASE's scorer (measured_score), not taken from the body |
| .github/workflows/budget-raise-gate.yml | GAP: obeys the mandate grant text with no agent-authorship test, see F1; event fields reach the shell only through env |
| .github/workflows/ci.yml | held: head_ref through env; run-name is built from fixed tokens, PR number, base.ref and sha; cancel-superseded step is GAP F5 |
| .github/workflows/codeql.yml | held: event shas through env only |
| .github/workflows/dependabot-automerge.yml | held: pull_request_target, but checks out BASE with persist-credentials false; gated on author and actor dependabot[bot] and a same-repo head; update-type from fetch-metadata; approves non-code-owned paths only, and gate decides the merge |
| .github/workflows/governance.yml | held: event shas and numbers through env (machinery_ratchet --check-event); body-patch step is a self-test |
| .github/workflows/nightly.yml | held: record-PR automerge approves only after `guard` (a row-only diff predicate); reviews read and dismissed by approver login; comment posted from a generated file through a JSON-encoded body |
| .github/workflows/pr-contract.yml | held: body, title and author read through gh_read_run into files and linted (policy_lint --pr-body, figure_lint, figure_block verify, preflight, carry_audit); refusals only, no grant; HEAD_REF through env |
| .github/workflows/tests.yml | held: head_ref through env and checkout `ref:`; the 3 `${{ inputs.* }}` in run lines are prelude-computed lane names (tools/ci/prelude.py:693,701), not caller text |
| dev/audit/harnesses/owner_only_channel.py | FP: test fixture (fake gh) |
| dev/audit/rounds/round6/D11/fix/codeowners_gap.py | FP: literal `${{ github.event.pull_request.base.sha }}` strings it lints for |
| tests/card_browser.mjs | FP: DOM document.body |
| tests/closure.py | FP: AST tree.body |
| tests/features.py | FP: fixture `.message` attribute |
| tests/finite_boundary.py | FP: AST .body |
| tests/mutation_table.py | held: compares HEAD's own subject to a constant (its own drain commit) |
| tests/stress.py | FP: AST .body |
| tests/typing_ruler.py | FP: self.title attribute |
| tools/audit/carry_audit.py | held: reads issue and PR bodies and comments for Carry markers, and refuses on mismatch; grants nothing |
| tools/audit/seat/gh_read_run.py | held: read-only gh wrapper |
| tools/audit/seat/record_row.py | held (LLM05): PR title into the delivery row via row_line, which flattens newlines and replaces `|` (record_row.py:152) |
| tools/audit/seat/ref_privacy.py | held: reads ref contents to refuse private-data leaks |
| tools/ci/alert_list.py | held: parses a sha out of alert/run titles built from ci.yml's fixed run-name |
| tools/ci/gate.py | held: run titles come from the fixed run-name format; GITHUB_EVENT_PATH payload read for numbers and shas |
| tools/ci/prelude.py | held: event payload read for event name, shas and numbers; outputs are computed lane names |
| tools/ci/sweep.py | FP: constants naming event fields |
| tools/ci/sweep_selftest.py | FP: self-test fixtures |
| tools/policy/agreement.mjs | FP: lint fixtures that quote shell=True programs |
| tools/policy/agreement_py.py | FP: lint over the tree's programs |
| tools/policy/brief_lint.mjs | held: lints in-tree briefs |
| tools/policy/budget_raise_gate.py | GAP F1 (mandate_state); review path drops agent-declared reviews (AGENT_DECLARED), and the score is re-executed from base (held) |
| tools/policy/check-wave-script.mjs | held: lints .claude/workflows scripts (in tree) |
| tools/policy/field_coverage.mjs | FP |
| tools/policy/figure_lint.mjs | held: lints the body's figures and executes none (figure_block's docstring: 'never executed') |
| tools/policy/friction_issues.mjs | held: matches an existing issue by exact title to dedupe its own filings; nothing executed |
| tools/policy/policy_lint.mjs | held: every exec is execFileSync/spawnSync with an argv (no shell); --pr-body is lint only |
| tools/policy/policy_lint_mutants.mjs | FP: mutant fixtures |
| tools/pr/cancel_superseded.py | GAP F5: a `Fix review: merge` comment protects runs whoever wrote it |
| tools/pr/merge_main_bot.py | held: compares its own commit's message to its SUBJECT constant |
| tools/pr/preflight.sh | held: refuses closing keywords not in the intended list |
| tools/pr/prepr.sh | held: seat-side pre-PR lint of the seat's own body |
| tools/site/build_docs.mjs | held (LLM05): page titles HTML-escaped with esc() (build_docs.mjs:218); input is in-tree docs |

## Other checks that held
- Workflow shell injection (LLM05): 57 untrusted `${{ }}` expressions across .github/workflows; 0 inside a `run:` body other than 3 prelude-computed `inputs.*` (script in the session log; reproduce by scanning `run:` blocks for github.event.*body|title|head_ref|comment and inputs.*).
- release.yml `inputs.tag` reaches the shell only through env and is checked with an anchored `[[ =~ ]]`.
- figure_block.py: the registry is read from BASE (`git show <base>:tools/pr/figure_registry.json`) and `verify` executes nothing. The body cannot choose a command (the 'figures a job re-executes' clause).
- dependabot-automerge.yml: pull_request_target, but it never checks out the head.
- SLSA tag ruleset `release-tags-protect` is active on refs/tags/v* (creation, update, deletion, non_fast_forward).
- The verdict reader on the merge path (proof_watch.py:96,294) checks VERDICT_AUTHORS.
- Badge tests_are_added: 59/59 window merges touching production .py also touch tests/.
- Window merge enumeration: 116 subjects, 116 PR numbers; merge_commit_sha from the API equals the git merge for 116/116 (the #677 trap checked by set, not totals).
