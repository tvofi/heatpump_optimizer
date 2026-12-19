#!/usr/bin/env bash
# Perturbation arm for dup_clusters.py (D11 M3 duplication, round 12, seat D11-s2).
# Run from a DISPOSABLE worktree root at 20d2f3a9e5 (it edits files and restores them with git checkout).
# Each line: finding | file edited | baseline readings | perturbed readings. Every edit replaces one copy with a pointer.
# Command: bash dev/audit/rounds/round12/D11/s2/perturb.sh
set -euo pipefail
export PYTHONPATH=tests/hastub
H="python3 $(dirname "$0")/dup_clusters.py"
pert(){ f=$1; file=$2; old=$3; new=$4
  b=$($H --finding $f | grep -E '^RESULT (dup|div|red)' | cut -d' ' -f2 | tr '\n' ' ')
  python3 - "$file" "$old" "$new" <<'PY'
import sys,re
p,old,new=sys.argv[1:]
s=open(p).read(); s2=re.sub(old,new,s,count=1,flags=re.S)
assert s2!=s, "perturbation did not apply"; open(p,'w').write(s2)
PY
  a=$($H --finding $f | grep -E '^RESULT (dup|div|red)' | cut -d' ' -f2 | tr '\n' ' ')
  git checkout -q -- "$file"
  echo "$f | $file | baseline: $b| perturbed: $a"; }
pert F1 .claude/skills/steward/SKILL.md 'IF your branch turned any required check red, THEN.*?Naming a trigger is not the analysis\.' 'IF your branch turned any required check red, THEN follow `defect-root-cause.md` "Enforcement".'
pert F2 dev/governance/decisions/0007-after-this-session-owner-approval-per-pull-request.md 'approval of a policy change is given as an approving GitHub\s+review\*\*, which `main-protect`.s code-owner rule requires' 'approval of a policy change is given as described in CLAUDE.md'
pert F3 .claude/skills/steward/SKILL.md 'IF `fast` fails with `INHERITED CLAIMS`.*?push nothing\.' 'IF a claim, closure or pin check is red, THEN `ci-autofix.md` decides.'
pert F4 tests/README.md 'The owner file at `/tmp/hpo-gate.lock/owner` carries.*?while one waits\.' 'The lease terms are `gate-scoping.md`.s.'
pert F5 dev/governance/roles/root-cause.md 'It is: a named cause, a named process state.*?not\s+to build one\.' 'It is what `CLAUDE.md` names.'
pert F6 dev/audit/README.md 'It sets a private `HPO_PLANDATA` under that root before any Node harness;' 'Its Node-harness temp rule is `COMMON.md`.s;'
pert F7 dev/governance/roles/fixer.md 'The owner.s rulings in\s+`dev/programme/RULINGS.md` bind you\.' 'Rulings: `CLAUDE.md`.'
pert F8 dev/governance/dimensions/D13.md 'being measurements, no 20% bar of `proposal-triage.md` applies' 'their exemption is D11.s'
pert F9 dev/governance/dimensions/criteria/D10-criteria.md '> Adherence to home assistant integration platinum quality requirements\.' 'The owner.s brief is quoted in `D10.md`.'
pert F10 dev/governance/roles/orchestrator.md '\*\*A ready critical-path group starts regardless of every cap\*\*' '**Decision 0015 item 6 applies**'
pert RF1 dev/programme/RULINGS.md '- 2026-11-13: "outside and owner filed findings.*?explicitly deferred by the owner or outsider"\.' ''
