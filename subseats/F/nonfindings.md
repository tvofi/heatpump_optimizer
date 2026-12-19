# D11 s3 (F list) -- M4/M5 non-findings: controls that fired

Run from tree root (baseline 20d2f3a9, perturbations in private clone $MYDIR/tree, restored).

- `bash .claude/hooks/pre-bash.sh --self-test` -> `46 passed, 0 failed`; e2e stdin `pkill -f x` -> rc=2 with refusal text; `kill 123` -> rc=0; wrapper final `exit 2`->`exit 0` mutation -> `FAIL END TO END: pkill exits 2`; dropping pkill from the name arm -> 5+ FAIL; dropping "pull" from MOVERS -> `FAIL guard: git pull ...`.
- `bash .claude/hooks/pre-edit.sh --self-test` -> `28 passed, 0 failed`; e2e Edit VERSION (detached) -> rc=2; relative `VERSION` -> rc=2; const.py -> rc=0; mutations: STAMPED minus VERSION -> `FAIL VERSION on a branch is refused`; RELEASE_NOTES path typo -> 4 FAIL; wrapper exit -> 3 FAIL.
- `bash .claude/hooks/stop-selfcheck.sh --self-test` -> `29 passed, 0 failed`; final exit 2->0 -> 4 FAIL; active-flag inversion -> 5 FAIL; dropping `\.claude/`, `\.github/`, `dev/governance/`, `docs/HANDOVER\.md` prefixes -> FAIL each. Planted citation in CLAUDE.md (branch diff empty) -> `stop-selfcheck rc=2` with `[citations] CLAUDE.md:221`.
- `bash .claude/hooks/session-start.sh --self-test` -> `24 passed, 0 failed` (toolchain/role-pack arms carry their own REFUSE cases).
- `bash .claude/hooks/always-fails.sh --self-test` -> prints `0 passed, 1 failed`, exits 2 (the --hooks negative fixture fires).
- `node tools/policy/policy_lint.mjs --hooks` -> `HOOKS ok: 4 wired hook(s)`; with pre-bash unwired from settings.json (and .agents/hooks.json regenerated) -> `NOT WIRED PreToolUse .claude/hooks/pre-bash.sh` / `HOOKS REFUSED: 1 of 4`.
- `python3 -I tools/policy/agy_hook_bridge.py --self-test` -> `76 passed, 0 failed`; crafted Antigravity payloads from cwd .agents: CommandLine `pkill -f x` -> `{"decision": "deny"...}`; `kill 12` -> allow; TargetFile VERSION -> deny; ReplacementChunks `## 9.9.9` into RELEASE_NOTES.md -> deny.
- `node tools/policy/rules_sync.mjs --check` -> ok at baseline; hand edit of .cursor/rules/gate-scoping.mdc, .claude/rules/gate-scoping.md, .agents/skills/steward/SKILL.md, .agents/skills/policy-rules/SKILL.md, .agents/hooks.json -> `DRIFT ...` rc=1 each; orphan .cursor/rules/orphan.mdc, .claude/rules/orphan.md, .agents/skills/orphan/SKILL.md -> `ORPHAN ...` rc=1 each; `--self-test` -> `17 passed, 0 failed`.
- `node tools/policy/policy_lint.mjs` -> `TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 97 error(s) hold 285 pins across 12 check classes`; planted dangling citation in AGENTS.md -> `[budgets] AGENTS.md: 14 lines exceeds its cap of 13` + `[citations] AGENTS.md:14` rc=1.
- `node tools/policy/check-wave-script.mjs` -> `302 passed, 0 failed` (covers web-fix-wave.js, audit-find.js, audit-plan.js, audit-verify.js).
- `node tools/policy/fragments_sync.mjs` -> `FRAGMENTS ok: 13 canonical fragment(s) ... across 4 script(s)`; `--self-test` -> `20 passed, 0 failed`.
- `python3 -I tools/audit/carry_audit.py --self-test` -> `462 checks, 0 failed`.
- M5 VERSION / manifest version / RELEASE_NOTES heading in a branch: enforced in CI by `tools/pr/prepr.sh` version_edit (pr-contract step 5, prepr.sh:1736, three-dot, --text) and locally by pre-edit; a Bash write (`echo 9.9.9 > VERSION`) passes pre-bash (rc=0) but is refused by the CI step -- not a finding.
- M5 author identity (CLAUDE.md Identity): pr-contract passes `--author` and the commits listing to policy_lint (pr-contract.yml:225-388) -- mechanised.
- M5 attribution trailers: tools/pr/app_push.sh:522 refuses a commit carrying a tool's attribution trailer -- mechanised at push.
- M5 budget raise justification: budget_raise_gate.py JUSTIFICATION_SCORE regex (line 159) with self-test cases -- mechanised.
- M5 single handover: tests/entities.py:20227 `exactly one handover` -- mechanised.

## Leads / not demonstrated (no finding)
- `.agents/hooks.json` commands are `python3 -I ../tools/policy/agy_hook_bridge.py ...` (rules_sync.mjs:82-85): resolves only when the harness runs hooks with cwd `.agents/`; from the repo root it is `can't open file ... rc=2`. The bridge self-test never executes the generated command strings. Antigravity's hook cwd could not be verified here.
- gate-scoping.md "never a full derive_closures.sh off Linux": tests/derive_closures.sh:114 refuses off Linux only for `--cases`; the full arm has no uname refusal. Not run (minutes of traced CPU; downstream closures/closures-autofix CI may repair), so not shown passing every gate.
- RELEASE_NOTES heading predicates (pre-edit `startswith("## ")`, prepr `^[-+]## `) do not see `##<tab>v` or `##v`; low, stamp writes `## `.
- brief_lint.mjs over rosters/carries: run hit the 300 s timeout on the shared box; provisional.
