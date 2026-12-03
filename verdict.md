Fix review: merge 2062f290fe23e643e87c3f972689c675a112742a

bus-nonce: 53e38491e5f54ffd92d37250fd45f60e
pending-ci: gate

## Evidence

- Round: first (review_packet: `Review scope: full (first round: no --reviewed-head)`). Head measured: 2062f290fe23e643e87c3f972689c675a112742a, which is the body's `## Head`. The worktree was a detached checkout at that SHA. Each mutant ran in its own `git archive` copy, so nothing was restored by hand.
- Roles current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` printed nothing (checkout at origin/main 00c776842f).
- Merges with main: `git merge-tree --write-tree origin/main 2062f290` rc=0 with `LEDGER-MERGE: resolved tests/closures.json` (ev/merge-tree.txt).
- Step 1, mutation proof for production: I replaced `services.py` with the merge base's copy (1951a954), then ran `PYTHONPATH=tests/hastub python3 tests/features_surface.py`. Result: `195 of 579 FEATURE CHECKS (surface) FAILED` rc=1, matching the body's figure. Every failure is in the admin span: the Unauthorized and UnknownUser pair x12 shapes for each of the 8 actions, plus "the admin gate wraps exactly the eight", "every other registered action is plain (registered: sixteen)" and "each admin action keeps its response mode through the helper". The mutant handlers ran and returned or wrote (for example `factory_reset` returned `{'reset': 'e1', 'scope': 'learners'}`), so the tests see the absence of the gate. At the head: `ALL 579 FEATURE CHECKS (surface) PASSED` rc=0 (ev/fs_head.log, ev/fs_msvc.log).
- Step 1, card mutants (each after `tests/plan_view.py`, `NODE_OPTIONS=--max-old-space-size=8192 node tests/card.mjs`; ev/card_*.log):
  - At the head: `ALL CARD CHECKS PASSED`.
  - `isAdmin` returns true: `10 CARD CHECK(S) FAILED`, every one an `admin gate: non-admin ...` check. The body quotes 6 at the earlier head plus 4 new checks at 75b22f3e, which totals 10.
  - `if (!isAdmin(this.host.hass)) return false;` deleted from `SetupPage.openPicker`: `3 CARD CHECK(S) FAILED`, exactly the body's mutant A trio.
  - Health checklist predicate `(admin || !ADMIN_ACTS.has(act))` replaced by `true`: `1 CARD CHECK(S) FAILED` ("non-admin health checklist keeps the power step but no Assign"), the body's mutant B.
  - Extra mutant, the inbox predicate `(isAdmin(host.hass) || !ADMIN_ACTS.has(row.act))` replaced by `true`: `1 CARD CHECK(S) FAILED` ("non-admin inbox keeps its rows and try_degree but no admin action buttons").
- Step 3, null control: at the head and in the mutant, the read-only and plain actions pass, because all 384 failures are confined to the admin span. The admin and no-user rows pass at the head.
- Step 6, class enumeration. I re-derived it with an independent extractor read of the card at the head, not from the fixer's list. There are 12 `callService(` sites, all with literal service names. 8 call admin actions (debug_collect 11271; apply_schedule 11592 and 13877; assign_entity 11636 and 14727; restore_learned_snapshot 11646; apply_topology 14499 and 15661), and each is reached only behind an `isAdmin` or `ADMIN_ACTS` guard: `healthDebugHtml` 11285, the inbox row filter 10766, the what-if Save 13302, `SetupPage.openPicker` 14328, `tankBarHtml` 14482 and the layout bar 15076. The other 4 (set_boost, apply_manual_plan, clear_manual_plan, simulate_plan) are plain. The picker routes all pass through `openPicker`: the diagram listeners at 14585 and 14593 via 14524, and `openSetupSlot` at 11567 from the advisor ranking (11553) and from the inbox/Health `assign` act (11586). This matches the body's enumeration and dispositions. On the backend, every admin action of the 16 registrations goes through `async_register_admin_service`; the 8 others stay `hass.services.async_register`, as the table states. No integration code calls its own admin services through `hass.services.async_call`: every internal `async_call` targets another domain.
- Steps 4 and 5: the three-dot diff touches none of `VERSION`, `RELEASE_NOTES.md`, `manifest.json`, either claim file or any `*_budgets.json`. `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- Step 14: the `tests/closures.json` movement is the stub helper module that this PR adds and that ten scripts now read (UNDER-SCOPED, per `ci-autofix.md`), plus a re-record of `features_surface.py`. Both are earned by the new import.
- Floor: CI's `tests / nightly-ha (2025.6.0)` is success at this head. That run used real Home Assistant at the declared floor, so the body's claim that `supports_response` is forwarded through the 2025.6.0 helper holds under a non-stub provider. The `tests / nightly-ha (stable)` red is the `helpers.typing` pair the body attributes upstream; it is outside the `owed-reds` set and owes no answer.
- Figures not re-derived by this seat: the real-HA 2025.6.0/2026.12.0 contract counts (70, 7 -> 2), the ha_floor record figures, archscore dS +0.0142, the entities, doc_claims and arch_score totals. Those are cited from the body and from CI's lanes at this head.
- CI: `merge_train.py classify 2062f290... --pr 4043`, still WAIT after ~32 min of polling (06:43-07:15 UTC), last line: `WAIT 2062f290fe23e643e87c3f972689c675a112742a pending: gate red: none`; returned with `pending-ci: gate` (ev/classify.log).

## Findings

none
