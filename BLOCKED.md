# BLOCKED: r11-d12-clamped-caps, body_push REFUSED BODY-LINT (resume step 3)

Question: the resume says each Forward-carry residual names `pending owner confirmation` or a live group that owns the seam, never R11-D12-clamped-caps; `carry_audit.py` (pr-contract, and body_push's lint arm) refuses any Forward-carry item with no `Carry:` destination, and no live group owns `_capacity_caps`, the config-flow silent step or `_dhw_build`. Which destination should Carry 0-3 name? fixer.md ("`Carry: <own group>` only names a pending owner or orchestrator ruling") and `carry_audit.own_carry_status` admit `Carry N: ... Carry: R11-D12-clamped-caps` as an indexed status line that lands nothing (so no fold loop), but the resume forbids naming this group, so it is pending owner confirmation and was not used.

State:
- Step 1: `git merge-tree --write-tree origin/main cd13f5d3680b` exit 0 (ledger drivers resolved `tests/structure_budgets.json` and `tests/closures.json`); no conflict, code untouched, handoff/r11-d12-clamped-caps stays cd13f5d3680bbe985d3e9d016b02aad876534416.
- Step 2: only `## Forward-carry` changed against BODY.md at 7fd2abcbdd42; the review-packet refusal (`Carry N` not named) is answered, the carry check refuses 4 items UNROUTED.
- Step 3: body_push exit 1, REFUSED BODY-LINT; nothing kept on origin.

The drafted `## Forward-carry` (the rest of the body is BODY.md at 7fd2abcbdd42 unchanged):

## Forward-carry

- Carry 0 (body item bf7add7b, the routing note): not built here; it is a routing note, not code. Residual at the head: no live roster group owns `_capacity_caps`, the config-flow silent step or `_dhw_build`, and `R11-INTAKE-R10-RESIDUE` is deferred, so Carry 1, Carry 2 and Carry 3 have no owning group; their routing is pending owner confirmation.
- Carry 1 (body item cdd1a448, `coordinator._capacity_caps` floor under p_min on a clamped install): not built here. Measured residual: row src-env, the envelope cap on its floor of 2.1 kW at p_min 3.0 now plans the pump off at those steps (over 82 → 0, breach > 0), against `_capacity_caps`'s docstring "can never take the pump away"; the proposed `max(floor, p_min)` is a `coordinator.py` change outside this group's files. Pending owner confirmation.
- Carry 2 (body item cf3de0a9, the config-flow silent-mode fraction whose ceiling is under p_min): not built here. Measured residual: row src-silent (fraction 0.6, p_min 3.0) plans the pump off in the window (over 82 → 0); the step accepts that fraction without refusal or warning. Its owner `R11-SEAM-config` is done (#3742). Pending owner confirmation.
- Carry 3 (body item eadb0f39, `_dhw_build`'s scalar `p_run_cap = min(caps)`): not built here, and unchanged by this PR (Figures, last line). Measured residual: one step capped at 0.0 moves the clamped DHW plan from 12.0 to 66.0 kWh at the base and 65.25 at the head, and the modulating plan from 8.6 to 2.2 kWh at both ends. Pending owner confirmation.


body_push output:

```
fill-red: `## Red checks` already names mutation; nothing written
pr-body ok: PR-BODY: 0 error(s) in <scratch>/body.md -- no budget leaf raised over 66f542ec14...cd13f5d368
REFUSE carry: UNROUTED body item 417b63a4 (## Forward-carry) [section]: '- Carry 0 (body item bf7add7b, the routing note): not built here; it is a routing note, not code. Residual at ' -- CARRY-AUDIT: 5 finding item(s): 1 routed, 4 unrouted, 0 bad destination(s), at origin/handoff/audit-r11-roster 8964a580bc
preflight ok
figures ok: FIGURES: 45 resolved, 0 not verified, 0 refused
figure blocks ok: figure_block verify: 0 stored block marker(s) refused
ref_privacy ok: ref_privacy --check at HEAD: 34 file(s) with a push site, 13 guarded, 471 line(s) added since 66f542ec14fd judged, 0 refused
ref_privacy (body) ok: no host identity in the body
body_push: the pr-body lint refuses this body (above), as open_pr.sh's prepr step 7 would; repair it and push again
body_push: REFUSED BODY-LINT
body_push: the refused body or its refusal record fails ref_privacy body-lines (above); nothing is kept on origin, the body stays at <scratch>/body.md
rc=1
```
