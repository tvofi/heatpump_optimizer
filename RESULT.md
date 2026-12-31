Fix done: bafd9cb66cd229cf78d7c6b12f09ba438298e110

# fix-r13-ha-selftest-step

Head bafd9cb66cd229cf78d7c6b12f09ba438298e110 is on handoff-wip/r13-ha-deps-pr3b, two commits on ad52e4eac4. BODY.md and TITLE.txt are beside this file. No pull request was opened.

## Done
- The stale-hash census has a counted self-test line, a scoped step in governance.yml and its recorded read set.
- ha-typing-bump.yml publish is classified by the pin reader (reader unchanged): a source step names the checkout's head as PINNED. The orchestrator note asked to classify or restore; the step form is new, so the reviewer should read it.
- Four raw git init/clone sites in tests/entities.py use the throwaway helper.
- The blank line in config_flow.py is back; module_excess_loc and recorded_at equal main's.

## Checks at the head
- selftest_wiring.py --check: 1 unwired before, 0 after.
- instrument-self-tests selection against 718a1296a7: MODE FULL (gate files changed), 148 run steps, run locally in parallel clones, not under the CI shell wrapper.
  - The five detached-reader steps failed in the first pass because the local driver did not write the scope file. Rerun with it: open-pr, pr-args, beatd and update-pr pass; prepr hit the driver's 2400 s limit (so the reader of unread names failed once), then passed alone: 637 passed, 0 failed.
  - verdict-bus failed once under load (1 of 314, "a dead holder's lock is taken over and released (P354)"). Run alone it passes 314 of 314 at this head and at ad52e4eac4.
  - Every other step passed.
- tests/entities.py: all 3527 checks pass.
- prepr.sh scoped (PREPR_SKIP_CODE, PREPR_SKIP_CLOSURES): rc 0; code steps and closures skipped. Red history was not read.
- D5 check scopes passed; scopes.json not edited.
