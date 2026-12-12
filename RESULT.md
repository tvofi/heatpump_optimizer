head=16f883df0a0bda82bd17d09015858a187d465492
target=16f883df0a0bda82bd17d09015858a187d465492
main=dc0facbae733e874449a7733d8f349964c8c68a0
merged-tree=65c84bef59d6f96d1f518ad9ac2ccd48c8c87a72
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out.  (ALL TEST SCRIPTS PASSED)
selftests rc=1 85 steps selected (selftest_scope select); 84 passed, verdict-bus (bash tools/audit/seat/bus.sh --self-test) failed once: "bus self-test: 261 checks, 1 failed"
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

NOTE: the verdict-bus failure did not reproduce: re-run alone afterwards (no other load) gave 'bus self-test: 261 checks, 0 failed', rc 0. First run overlapped run.sh and 84 other steps on one box, so likely load-flaky; the failing check line was cut from the log tail. Orchestrator may treat as env-flake and re-run verdict-bus. Steps were run by an emulation of governance.yml's job (launch + each selected step's run text via selftest_step.sh, untraced), not by GitHub.

--- verdict-bus log tail (first run) ---
verdict-bus 1
 main it was handed
  ok   adopt refuses when main holds no outside contract, moving nothing
  ok   no probe pipes a captured output into grep -q under pipefail (job 132617815989)
bus self-test: 261 checks, 1 failed
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Df8Y4D4nBP/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Df8Y4D4nBP/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Df8Y4D4nBP/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Df8Y4D4nBP/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Df8Y4D4nBP/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Df8Y4D4nBP/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Df8Y4D4nBP/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Df8Y4D4nBP/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Df8Y4D4nBP/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Df8Y4D4nBP/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Df8Y4D4nBP/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Df8Y4D4nBP/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Df8Y4D4nBP/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Df8Y4D4nBP/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Df8Y4D4nBP/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Df8Y4D4nBP/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Df8Y4D4nBP/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Df8Y4D4nBP/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Df8Y4D4nBP/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Df8Y4D4nBP/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Df8Y4D4nBP/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Df8Y4D4nBP/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Df8Y4D4nBP/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Df8Y4D4nBP/origin.git'

budget-raise-gate 0
machinery-ratchet 0
codeql-leg-scope 0
merge-fast-path 0
p3-move-ledger-and 0
temp-or-machine-path 0

--- owed-reds ---
governance / policy-docs
governance / wave-script
hassfest / hassfest
pr-contract / pr-contract
tests / arch-instrument
tests / briefs
tests / browser
tests / closure-scope
tests / closures
tests / coverage
tests / coverage-ratchet
tests / fast (3.14)
tests / mutation
tests / typing
validate / validate-hacs
