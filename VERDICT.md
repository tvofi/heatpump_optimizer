Fix review: blocked b22b0a739556f4d0d85a56662601e3708ebcffcc carry-missing: own-group

bus-nonce: ceaf665f0597455d724db2da2a0c6f46

## Block

- The body's `## Group carries` line "P1's vocabulary lands the diverter's A leg at the buffer's top port, not a T on the mid-port pipe, and the exchanger return at the heat-pump inlet, not the bottom pipe's T, as the owner's reference plant has them; the view draws the vocabulary." ends `Carry: R11-OWNER-TWO-TANK-COUPLING-COP`. This PR is that group's P3. Under fixer.md ("A finding in your own group's seam is built in this PR, not carried. `Carry: <own group>` only names a pending owner or orchestrator ruling, or a split part the approved plan names") and fix-review.md step 10, an own-group carry that names neither exception blocks. The line names no ruling and no plan part. It has also not landed: the roster on handoff/audit-r11-roster at 063a032bcd66dea46183c82204cc1809ab8f2ee5, origin/main's roster and `dev/programme/carries/` hold no text about the A leg, the mid-port T or the exchanger return. The group is `in-review` (#4333 open), so it is not receivable either. Repair: either build it here (process_plant's two-tank vocabulary plus the view), or name the ruling or the approved plan's part that owns it and land it there.

## Findings

- Note: carry-missing: the body routes P2's Carry 2 / Carry 5 (ten `_FANOUT` roles, e8d8bad2 / 93ed3cfb) to R11-OWNER-ROLE-SLOT-PICKERS, whose `resume.stage` is `done` (#4347), so the destination cannot receive it. The item is still in R11-OWNER-SETUP-PROCESS-VIEW's own carry list (`carries-open`) at 063a032bcd. Re-route it to a live owner or a carry file. Carry: dismissed: settled with this PR's block; the fixer re-routes it in the same repair
- Note: figure: the body says `git diff b6ef3c1abfd429c1a32d2b95c03d62b27bfcb668 HEAD -- tests/structure_budgets.json` "prints nothing". At this head it prints `module_excess_loc` 21589 -> 21587 and `recorded_at`. That is main's movement through the merge, a decrease. Three-dot against the merge base, the raise (`class_excess_loc` 16409->16440, `max_class_loc` 7439->7443, `module_excess_loc` 21492->21587) is #4333's, as the body states. Carry: dismissed: paperwork, restate at the repaired head

## Evidence

- Round 1 (full review, no --reviewed-head). Head re-read at the end over REST: `b22b0a739556f4d0d85a56662601e3708ebcffcc`, unmoved.
- Merge: `git merge-tree --write-tree origin/main b22b0a739556f4d0d85a56662601e3708ebcffcc` exit 0, no conflict (origin/main d178aa90ce).
- Stack: #4333 is open, head 5bf3742a41. `review_carry.py b6ef3c1a 5bf3742a` prints FRESH-REVIEW: since b6ef3c1a, #4333 added test-only commits (killing checks, survivor triage, pins). The stack's own delta was measured against `git merge-tree --write-tree origin/main b6ef3c1a` = b7ea136dd7. Production in that delta: process_plant.py, services.py and services.yaml, strings and six translations, and the card JS.
- Mutation proof (step 1), the reviewer's own hand mutants, each in a `git archive` copy (ev/py_mutant_driver.sh, ev/card_mutant_driver.sh; results in ev/mutants.txt):
  - M0, inert whitespace in services.py:254: `ALL 841 FEATURE CHECKS (surface) PASSED` (null control).
  - M1, process_plant.py:187 drops `not p.dhw_enabled or`: KILLED, `(g) the exchanger answer is refused on every tank but a separate one`.
  - M2, services.py:1180 passes dhw=None instead of the write's `dhw`: KILLED, same check, 2 FAILED.
  - M3, process_plant.py:201 `typical=separate`: KILLED, `(g) apply_topology stores the separate tank's exchanger answer`.
  - M4, process_plant.py:193 `in DHW_EXCHANGERS` -> `is not None`: KILLED, `an unrecognised stored exchanger reads as the typical coil`.
  - M5, services.py:254 drops `process_plant.DHW_ANSWERS` from the schema: KILLED, 4 FAILED.
  - Card mutants, judged by `node tests/card.mjs` after `tests/plan_view.py`:
    - J0, inert rename-spacing: `ALL CARD CHECKS PASSED` (null control).
    - J1, plumbingHtml drops the `!isAdmin` gate: KILLED, `(e) plumbing editor: absent ... for a non-admin`. A first J1 run never applied because of a wrong line number; the driver now refuses an unapplied mutant, and the re-run is the result above.
    - J2, plumbingDrawn ignores the exchanger draft: KILLED.
    - J3, Save never clears the draft: KILLED.
- Partial-write check: handle_apply_topology runs `_refuse_plumbing` in the validation loop, and every validation finishes before the write loop starts, so a refusal on any target writes nothing on any target.
- Re-derived at the head (PYTHONPATH=tests/hastub):
  - `tests/features_surface.py`: ALL 841 PASSED.
  - `node tests/card.mjs`: ALL CARD CHECKS PASSED.
  - `node tests/card_drift.mjs <merge-base>`: `49 state(s) moved and claimed, 1 identical`.
  - `env_drift.py --claims-only <merge-base>`: `claims hygiene ... ok`.
  - `tests/structure.py`: STRUCTURE RATCHET PASSED.
  - `closure.py no-copies`: clean.
  - `plant_cells.py` count: 954.
  - `archscore score.py --diff b6ef3c1a`: `dS +0.0000 NULL`.
- Not re-derived: golden.py drift runs, the vacuous probe, entities.py derive, prepr. These are CI's heavy runs or the body's earlier heads.
- Step 5: VERSION, manifest.json and RELEASE_NOTES.md are untouched three-dot.
- Step 4: claimed_drift.txt adds only #4333's config_flow line. card_claimed_drift.txt claims the 49 states card_drift moves.
- Step 16: not reached. apply_topology is a config write, not an actuator write.
- CI: `merge_train.py classify b22b0a739556f4d0d85a56662601e3708ebcffcc --pr 4359` printed WAIT (rc 3) from 14:55 to 15:15 UTC. Last line: `WAIT b22b0a739556f4d0d85a56662601e3708ebcffcc pending: gate red: none` (ev/classify.log). In the packet digest, these owed checks are red: tests / mutation, tests / coverage-ratchet and budget-raise-gate. The body answers all three as #4333's. The block does not rest on CI.
