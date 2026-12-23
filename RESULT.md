head=c5a8801ae565233a86f25244cf84690123a0d684
target=HEAD
main=c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
merged-tree=82cdaa9a7775ab8b046f6b793b122155e33351ab
scope=closures-only (all other checks at this head are GitHub's: pass or skipped at 01:45Z; only tests / closures cancelled at timeout, gate red for it, pr-contract pending)
closure-scope case=full scripts=45
derive_closures rc=0
closure-check rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes:
- case=full because .github/workflows/tests.yml is in the diff. closure-scope's own script list is empty on a full case; 45 is the number of scripts the full arm planned and recorded, each with exit 0.
- closure-check: "committed closures cover every file this run touched".
- Differences from the GitHub job: python 3.14.7 (the seat's venv-ci), where the job pins 3.13; 4 recording lanes, where the runner uses 3; strace was already installed, so the apt step was not run.
- GOLDEN_REF was set to the main sha above. The job uses HEAD^1, which is main on GitHub's merge commit but the PR head on this locally made merge.
- The "all other checks" statement in the scope line is copied from the brief and was not re-verified here.
