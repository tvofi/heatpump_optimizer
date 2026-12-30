## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-cloud-m2-houses-456 model=inherit
- Role/Topic: `fixer` / `r12-cloud-m2-houses-456`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d`
- Expected return ref(s): `refs/heads/handoff-wip/r12-cloud-m2-houses-456`

---

Build ONE tiny, clean commit on top of `3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d` (`origin/handoff-wip/r12-cloud-m2-joined`) fixing items 4, 5, 6 (and `features.py:77499` stand-in) of `msg-r12-m2-houses-final-1850` (`origin/probe/pre-t-review-m2j-houses-3321d46d @ 7e09a7386e`):

1. Fetch `--no-tags origin refs/heads/handoff-wip/r12-cloud-m2-joined` and `origin/probe/pre-t-review-m2j-houses-3321d46d`, checkout `3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d`.
2. **Item 4 (`tests/guard_pins.py`, `r12-late-4967-1b`)**: change the comparison power from `4.3 kW` to **`2.8 kW`**, and verify it fails RED when `valve_store.py:917`'s averaging is removed at BOTH `100` and `300 L`, and passes GREEN with it restored!
3. **Item 5 (`tests/guard_pins.py`, `arbiter_inputs` stale readings)**: add a stale room reading (`room_r.ok=False`) and a stale outdoor reading (`out_r.ok=False`) to the pin that tests stale tank readings.
4. **Item 6 (`custom_components/heatpump_optimizer/emitter_learning.py:4`)**: fix the docstring that says `"any mix of emitter kinds within a zone"` so it accurately matches `docs/configuration.md:1456` (a zone with mixed emitter kinds stays at its nameplate).
5. **Second `_flow_target` stand-in (`tests/features.py:77499`)**: add `params=None` to the `_flow_target` stand-in at line 77499 (matching `77479` from `a0ecb90f99`).
6. Run WHOLE (unpiped):
   - `python3 tests/guard_pins.py`
   - `python3 tests/comment_ratchet.py`
   - `python3 tests/structure.py`
   - `python3 tests/closure.py canonical` and `python3 tests/closure.py no-copies`
7. Commit with author/committer `tvofi <70032254+tvofi@users.noreply.github.com>` (zero budget raises!), include the item 4 RED->GREEN proof at `2.8 kW` (`100` & `300 L`) and all exact `rc` + verbatim last lines + NOT RUN list in the commit body and status note, push ONLY to `refs/heads/handoff-wip/r12-cloud-m2-houses-456`, and stop cleanly.
