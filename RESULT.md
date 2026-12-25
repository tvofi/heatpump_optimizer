# ciproxy-tb-scope-a99100dc: record two entries of the self-test scope table

head=a99100dcd8408acb9f335891607de08c7db4151e
main=381da76e7e8f303993c2fafa6b79775b8ae1e422
tree=see `git rev-parse HEAD^{tree}` of this ref (commit on top of head)

Command (run at head, in a fresh clone):

    python3 -I tools/ci/selftest_scope.py record --step mutant-driver-anchors --step dev-controls

Command rc: 0

Output (full):

    | OK       0.0s launch
    | OK       1.8s dev-controls
    | OK       1.8s mutant-driver-anchors
    | OK       0.0s unread
    | selftest_scope: recorded 2 step(s) into ./tools/ci/selftest_closures.json; 0 failed [], 0 broken trace(s)
    | rc=0

git status --short (after the command):

    | M tools/ci/selftest_closures.json

Diff of tools/ci/selftest_closures.json against head (full):

    | diff --git a/tools/ci/selftest_closures.json b/tools/ci/selftest_closures.json
    | index e257291862..d49b1e4c87 100644
    | --- a/tools/ci/selftest_closures.json
    | +++ b/tools/ci/selftest_closures.json
    | @@ -5970,6 +5970,43 @@
    |     "objects": false,
    |     "git": []
    |    },
    | +  "d14-gh-inputs": {
    | +   "run_sha": "e90969ed965115de5f429faeb7faaba9b4bad1119c65c8ecd659d6eb14d91c67",
    | +   "files": [
    | +    ".claude/workflows/web-fix-wave.js",
    | +    "dev/audit/harnesses/livehead_cancels.py",
    | +    "dev/audit/harnesses/r10_rca_flush_dispatch.py",
    | +    "dev/audit/harnesses/r12_d14_gh_inputs.py",
    | +    "dev/governance/config/cfr_exclusions.json",
    | +    "tests/throwaway_git.py",
    | +    "tools/audit/repo_root.py",
    | +    "tools/audit/seat/gh_read.py",
    | +    "tools/audit/seat/ledger.py",
    | +    "tools/audit/seat/merge_train.py",
    | +    "tools/audit/seat/topic_grammar.py"
    | +   ],
    | +   "probes": [
    | +    ".",
    | +    "config",
    | +    "custom_components/heatpump_optimizer/manifest.json",
    | +    "dev",
    | +    "dev/audit",
    | +    "dev/audit/harnesses",
    | +    "objects",
    | +    "refs",
    | +    "tests",
    | +    "tools",
    | +    "tools/audit",
    | +    "tools/audit/seat",
    | +    "tools/policy/policy_lint.mjs"
    | +   ],
    | +   "dirs": [
    | +    "tools/audit/seat"
    | +   ],
    | +   "index": false,
    | +   "objects": false,
    | +   "git": []
    | +  },
    |    "day-chart": {
    |     "run_sha": "baf2fd4638f92c6a5b8d925f01b49a3d02568db7ee93785ddb86c60126ce82a4",
    |     "files": [
    | @@ -7288,6 +7325,43 @@
    |     "objects": false,
    |     "git": []
    |    },
    | +  "early-red-replay": {
    | +   "run_sha": "5115687d20665d4557df9e56b5fac0e34a0f1063fe5f8929026a9d6d078bd180",
    | +   "files": [
    | +    ".claude/workflows/web-fix-wave.js",
    | +    "dev/audit/harnesses/livehead_cancels.py",
    | +    "dev/audit/harnesses/r10_rca_flush_dispatch.py",
    | +    "dev/audit/harnesses/r12_d14_gh_inputs.py",
    | +    "dev/audit/harnesses/r12_early_red_replay.py",
    | +    "dev/governance/config/cfr_exclusions.json",
    | +    "tests/throwaway_git.py",
    | +    "tools/audit/seat/gh_read.py",
    | +    "tools/audit/seat/ledger.py",
    | +    "tools/audit/seat/merge_train.py",
    | +    "tools/audit/seat/review_strength.py",
    | +    "tools/audit/seat/roster_lib.py",
    | +    "tools/audit/seat/topic_grammar.py",
    | +    "tools/policy/fixtures/required-contexts.json"
    | +   ],
    | +   "probes": [
    | +    ".",
    | +    "custom_components/heatpump_optimizer/manifest.json",
    | +    "dev",
    | +    "dev/audit",
    | +    "dev/audit/harnesses",
    | +    "tests",
    | +    "tools",
    | +    "tools/audit",
    | +    "tools/audit/seat",
    | +    "tools/policy/policy_lint.mjs"
    | +   ],
    | +   "dirs": [
    | +    "tools/audit/seat"
    | +   ],
    | +   "index": false,
    | +   "objects": false,
    | +   "git": []
    | +  },
    |    "failure-log-reader": {
    |     "run_sha": "79b967aa875bee34c43b9c4194bda86510bdb0f9e98c3df4174bb87462f8852b",
    |     "files": [
    | @@ -8828,6 +8902,7 @@
    |     "files": [
    |      ".gitignore",
    |      "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js",
    | +    "dev/audit/harnesses/mutant_guard.py",
    |      "tests/card.mjs",
    |      "tools/audit/carry_audit.py",
    |      "tools/audit/seat/r10_deeplink_mutants.py",
    | @@ -8841,6 +8916,7 @@
    |      "custom_components",
    |      "custom_components/heatpump_optimizer",
    |      "custom_components/heatpump_optimizer/www",
    | +    "dev/audit/harnesses",
    |      "tests",
    |      "tools/audit",
    |      "tools/audit/seat"
    | @@ -17188,80 +17264,6 @@
    |      "merge-base",
    |      "show"
    |     ]
    | -  },
    | -  "d14-gh-inputs": {
    | -   "run_sha": "e90969ed965115de5f429faeb7faaba9b4bad1119c65c8ecd659d6eb14d91c67",
    | -   "files": [
    | -    ".claude/workflows/web-fix-wave.js",
    | -    "dev/audit/harnesses/livehead_cancels.py",
    | -    "dev/audit/harnesses/r10_rca_flush_dispatch.py",
    | -    "dev/audit/harnesses/r12_d14_gh_inputs.py",
    | -    "dev/governance/config/cfr_exclusions.json",
    | -    "tests/throwaway_git.py",
    | -    "tools/audit/repo_root.py",
    | -    "tools/audit/seat/gh_read.py",
    | -    "tools/audit/seat/ledger.py",
    | -    "tools/audit/seat/merge_train.py",
    | -    "tools/audit/seat/topic_grammar.py"
    | -   ],
    | -   "probes": [
    | -    ".",
    | -    "config",
    | -    "custom_components/heatpump_optimizer/manifest.json",
    | -    "dev",
    | -    "dev/audit",
    | -    "dev/audit/harnesses",
    | -    "objects",
    | -    "refs",
    | -    "tests",
    | -    "tools",
    | -    "tools/audit",
    | -    "tools/audit/seat",
    | -    "tools/policy/policy_lint.mjs"
    | -   ],
    | -   "dirs": [
    | -    "tools/audit/seat"
    | -   ],
    | -   "index": false,
    | -   "objects": false,
    | -   "git": []
    | -  },
    | -  "early-red-replay": {
    | -   "run_sha": "5115687d20665d4557df9e56b5fac0e34a0f1063fe5f8929026a9d6d078bd180",
    | -   "files": [
    | -    ".claude/workflows/web-fix-wave.js",
    | -    "dev/audit/harnesses/livehead_cancels.py",
    | -    "dev/audit/harnesses/r10_rca_flush_dispatch.py",
    | -    "dev/audit/harnesses/r12_d14_gh_inputs.py",
    | -    "dev/audit/harnesses/r12_early_red_replay.py",
    | -    "dev/governance/config/cfr_exclusions.json",
    | -    "tests/throwaway_git.py",
    | -    "tools/audit/seat/gh_read.py",
    | -    "tools/audit/seat/ledger.py",
    | -    "tools/audit/seat/merge_train.py",
    | -    "tools/audit/seat/review_strength.py",
    | -    "tools/audit/seat/roster_lib.py",
    | -    "tools/audit/seat/topic_grammar.py",
    | -    "tools/policy/fixtures/required-contexts.json"
    | -   ],
    | -   "probes": [
    | -    ".",
    | -    "custom_components/heatpump_optimizer/manifest.json",
    | -    "dev",
    | -    "dev/audit",
    | -    "dev/audit/harnesses",
    | -    "tests",
    | -    "tools",
    | -    "tools/audit",
    | -    "tools/audit/seat",
    | -    "tools/policy/policy_lint.mjs"
    | -   ],
    | -   "dirs": [
    | -    "tools/audit/seat"
    | -   ],
    | -   "index": false,
    | -   "objects": false,
    | -   "git": []
    |    }
    |   }
    |  }

Not done in this run: the seat-comms addendum (fetch of seat_comms.sh, init, heartbeat, inbox) was not run. Its inbox
executes orchestrator commands, so it was left out of this job; the result above does not depend on it.

VERDICT: PASS
