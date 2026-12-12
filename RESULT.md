head=38c1f10d2c85585abee1eda7ec1ec22db026b36e
target=38c1f10d2c85585abee1eda7ec1ec22db026b36e
main=dc0facbae733e874449a7733d8f349964c8c68a0
merged-tree=d4c5691a0de2c8ac3fb9ea4aa3ef884cd12937ac
run.sh rc=1 MODE: SCOPED -- 37 script(s) run, 4 scoped out.
selftests rc=1 selftest_scope.py select chose 83 steps (replayed via governance.yml's steps, 85 runs incl. launch/unread); failed: owner-only-channel, self-tests-outside-seat
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

owed-reds (print only) rc=0:
codeql / Analyze (actions)
codeql / Analyze (javascript-typescript)
codeql / Analyze (python)
gate
governance / env-matrix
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

## run.sh rc=1: typing_ruler.py FAILED (real, not env): mypy census grew in custom_components/heatpump_optimizer/slab_seed.py: errors recorded 0, measured 1; by_code[no-any-return] recorded 0, measured 1
```
########## python3 tests/typing_ruler.py ##########

=== typing ruler, source-only (no toolchain needed) ===
  ok   every recorded typing count is a finite non-negative integer
  ok   type_ignores did not grow
  ok   the typing job's hashed lock installs the recorded pins
  ok   no mypy configuration exists to suppress error codes from
  ..   census recorded  [0 errors across 0 codes at d8c47a7b02be]
  ok   guard 5: a failing pinned run reddens a check here
  ok   guard 5: a passing pinned run does not
  ok   guard 5: guard 2 refuses an unpinned interpreter rather than measuring
  ok   the budget barrier refuses every non-finite or malformed count
  ok   and both lanes refuse a NaN budget before comparing
  ok   the lock check refuses a lock that disagrees with the budget
  ok   guard 5: unset prints how to enable it and fails nothing

=== typing ruler (mypy 2.4.1, homeassistant-stubs 2026.9.3, stub-free) ===
  ok   every recorded typing count is a finite non-negative integer
  ok   interpreter is at least Python 3.14.2
  ok   mypy is pinned at 2.4.1
  ok   homeassistant-stubs is pinned at 2026.9.3
  ..   third-party resolution (chosen by the stubs, recorded not asserted)  [aiohttp==3.14.5, numpy==2.5.5, scipy-stubs==1.18.1.1, threadpoolctl==3.8.0, voluptuous==0.16.0]
  ok   every third-party requirement is installed
  ok   mypy exited 0 or 1 (clean, or errors found)
  ok   production-only by construction: every error line is under custom_components/heatpump_optimizer/

########## errors by module (reported, not ratcheted) ##########
  slab_seed.py                        1
  FAIL errors did not grow  [recorded 0, measured 1 (+1)]
  FAIL by_code[no-any-return] did not grow  [recorded 0, measured 1 (+1)]
  ok   type_ignores did not grow

2 of 10 typing-ruler checks FAILED
  FAIL the pinned census passed under HPO_TYPING_PYTHON  [/opt/hpo/venv-ha/bin/python exited 1; its own output is above. A non-zero exit is the census growing, or guard 2 refusing an unpinned interpreter]

1 of 12 typing-ruler source checks FAILED
>>> FAILED: python3 tests/typing_ruler.py

SKIP: tests/ha_contract.py (scoped out: no changed file is in its measured closure of 37 file(s))

########## python3 tests/manual_plan.py ##########

=== Manual plan override ===
```

## selftests: owner-only-channel (rc 1): 'SCOPES null' arm; check_scopes does not classify the PR's new files dev/audit/intake/4239/{plan_only_continuation,repro_slab_restart,zero_energy_restart}.py
```
ok   P7: the guard refuses an owner-only finding id in a ref name, quoting neither the id nor the nonce
ok   P7: the guard refuses an owner-only finding id in a message, quoting neither the id nor the nonce
ok   P7: a comment or pull-request body holding the id is refused by its line
ok   P7 null: the same canary under a D15 id passes the guard, and so do the owner-only dimension's name and seat id
ok   P7 null: a guarded push whose commit message carries the canary under a D15 id lands on the scratch origin
ok   P7: the same push with the owner-only id is refused by the guard, and no ref of the scratch origin holds it
ok   P10: owner-only seat: the canary seat is refused, no pair written, no twin path printed
ok   P10: owner-only estimate: a pair naming the canary seat is refused before any report is read
ok   P10: owner-only null: the same seat with the flag removed is admitted and its twin path printed
ok   P10: owner-only null: a D15 seat of the committed scopes is admitted beside an owner-only dimension
FAIL SCOPES null: the planned shape (five seats over four steps and five sources, an empty file universe, owner_only) passes check_scopes -- d: dev/audit/intake/4239/plan_only_continuation.py
   in no universe and not excluded: dev/audit/intake/4239/repro_slab_restart.py
   in no universe and not excluded: dev/audit/intake/4239/zero_energy_restart.py
ok harness citations: 0 harness(es) implementing a brief's rule the brief does not cite

ok   SCOPES: a planted overlap on the source axis is refused by the cell it names
ok   SCOPES: a planted orphan on the source axis is refused by the cell it names
ok   SET: the four readers of scopes.json's owner_only return one set over one table (true alone declares)
RESULT arms=48 failed=1
OWNER-ONLY CHANNEL BROKEN: SCOPES null: the planned shape (five seats over four steps and five sources, an empty file universe, owner_only) passes check_scopes
```

## selftests: self-tests-outside-seat (rc 1): check_scopes.py --self-test: D5 'classified in neither universe nor static' for the same three .py files; D6 for dev/audit/intake/4239/TRIAGE.md
```
FAIL D1 mode=cells seats=3 universe=118 [s1:118f/85612loc, s2:118f/85612loc, s3:118f/85612loc]
FAIL D5 mode=cells seats=10 universe=1053 [s1:17f/0loc/0u, s2:437f/0loc/0u, s3:60f/43229loc/0u, s4:59f/61889loc/0u, s5:83f/0loc/0u, s6:115f/0loc/0u, s7:1f/0loc/0u, s8:186f/0loc/0u, s9:71f/0loc/0u, s10:41f/0loc/0u]
   classified in neither universe nor static: dev/audit/intake/4239/plan_only_continuation.py
   classified in neither universe nor static: dev/audit/intake/4239/repro_slab_restart.py
   classified in neither universe nor static: dev/audit/intake/4239/zero_energy_restart.py
FAIL D6 mode=files seats=11 universe=408 [s1:15f/0loc/0u, s2:111f/0loc/0u, s3:119f/85612loc/0u, s4:1f/19506loc/0u, s5:155f/0loc/0u, s6:1f/0loc/0u, s7:2f/0loc/0u, s8:1f/0loc/0u, s9:1f/0loc/0u, s10:1f/0loc/0u, s11:1f/0loc/0u]
   classified in neither universe nor static: dev/audit/intake/4239/TRIAGE.md
FAIL D2 mode=cells seats=3 universe=118 [s1:118f/85612loc, s2:118f/85612loc, s3:118f/85612loc]
FAIL D5 mode=cells seats=10 universe=1053 [s1:17f/0loc/0u, s2:437f/0loc/0u, s3:60f/43229loc/0u, s4:59f/61889loc/0u, s5:83f/0loc/0u, s6:115f/0loc/0u, s7:1f/0loc/0u, s8:186f/0loc/0u, s9:71f/0loc/0u, s10:41f/0loc/0u]
   classified in neither universe nor static: dev/audit/intake/4239/plan_only_continuation.py
   classified in neither universe nor static: dev/audit/intake/4239/repro_slab_restart.py
   classified in neither universe nor static: dev/audit/intake/4239/zero_energy_restart.py
FAIL D6 mode=files seats=11 universe=408 [s1:15f/0loc/0u, s2:111f/0loc/0u, s3:119f/85612loc/0u, s4:1f/19506loc/0u, s5:155f/0loc/0u, s6:1f/0loc/0u, s7:2f/0loc/0u, s8:1f/0loc/0u, s9:1f/0loc/0u, s10:1f/0loc/0u, s11:1f/0loc/0u]
   classified in neither universe nor static: dev/audit/intake/4239/TRIAGE.md
SELF-TEST FAILED (accepted: owned twice False, unowned False; coverage arms {'null control: the live D16 and D17 pass': True, 'a D16 block owned by two seats is refused': True, 'a D17 seat emptied leaves its cells unowned': True, 'a D17 kind the enumerator does not print is refused': True, 'a prefix
```
