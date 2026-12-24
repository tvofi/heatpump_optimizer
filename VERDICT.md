Fix review: merge e418c45ad1fb3ca828f1c48f082181d10790b838

bus-nonce: 130641ce5d08999659b82c558db694dd
pending-ci: gate

Read as a delta from aae53e532b58 (`probe/pre-4915-aae53e53-local`): three commits, `tests/finite_boundary.py` (+71 -1) and 69 added files under `tests/mutation_ledger/killed_by/`. No production file changes, so the verdicts at a0fcecb38675, 484125722f45, 3d236d71863c and aae53e532b58 stand for the rest of the batch.

- **The test commit, 06860ac2.** A peek that never stops asking now fails its check with a counted limit, where the script used to hang. Two mutants of `store.py` that could only time out before can therefore be judged.
- **The 69 pins.** I checked every file against this head: the anchor is unique, the recorded line still stands in the named file, the script named as killer exists, and the reason records the unchanged run green and the mutant red. All 69 hold. The last eight, e418c45a, were also read one by one.
- **One pin is made by hand**, `store.py` `async_wait_for_read` GUARD_OFF, and its reason says so. Its two logs show the mutant failing four checks of `tests/finite_boundary.py`, without a timeout, and the unchanged script passing 164 of 164 on the same machine.
- **`tests/finite_boundary.py` on a second machine**, at 5bcef59e, whose code and tests are the same as here: 164 of 164.

## Notes

- 11 of the 69 pins name `tests/typing_ruler.py` as the killer: the mutant breaks a type, and no behaviour check is recorded for that site. The ledger allows it. Carry: dismissed: a recorded kill by a script the gate runs
- Not run by me: the whole suites, the mutants themselves and the gate. Carry: dismissed: owed by the cloud test, see `pending-ci`
