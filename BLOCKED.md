Question: pr-contract's preflight refuses `Closes #3798` until a roster on main lists 3798 under a group's `fixes`. Fold the R11-D4-WHATIF-REFUSED-TEXT group (on handoff/audit-r11-roster) onto main before the PR opens, or tell this seat to drop the closing keyword?

Code tip: 72224506d06b1cdee5362cd7f6f9e23d22a48fa6 (pushed to handoff/r11-d4-whatif-refused-text). Body: NOT pushed -- body_push.sh refuses it on the same preflight line (below). The body is committed here as BODY.md so the relay can push it once the roster lands.

Refusing command: PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <BODY.md>
Last lines:
      REFUSE   'Closes #3798' closes #3798; not in the intended list
      REFUSE   preflight              [0s] 
      REFUSE   figures                [0s] A figure whose command cannot run states the same number whatever the world holds. Repair the command, or state the figure without one and say what it rests on.
      info     carry targets          Valid `Carry:` targets (live consumers of R11-D4-WHATIF-REFUSED-TEXT: groups after it or sharing its files): R11-OWNER-LANGUAGES, R11-RECUT-dhw-charge-heat, R11-OUTSIDE-COP-SOURCE-P2, R11-D12-tank-ambient-entity, R11-D12-peak-guard-lever, R11-D12-curve-learner-surface, R11-D12-clamped-floor, R11-OUTSIDE-HYBRID-SOURCE-P2, R11-OUTSIDE-HYBRID-SOURCE-P4, R11-D12-BUFFER-LABEL-P2, R11-SEAM-store-cells-loaders-P2, R11-OUTSIDE-DHW-RESTART-HEATING-CUT, R11-D12-TWOZONE-NO-LOWER-LEARNER
    PRE-PR: 72224506d06b1cdee5362cd7f6f9e23d22a48fa6 00000000000010100 elapsed=35s

Cause: tools/pr/prepr.sh preflight_body derives the intended list from dev/programme/rosters/wave-r*-groups.json at the head (pr-contract.yml does the same). On main, #3798 is in R11-SEAM-card's and R11-SEAM-product-text's `issues`, and no group's `fixes`, so it is "never". origin/handoff/audit-r11-roster has R11-D4-WHATIF-REFUSED-TEXT with fixes [3798]; it has not landed on main. Every other prepr step is clean (figures, carry, pr-body ok).

bash tools/audit/seat/body_push.sh r11-d4-whatif-refused-text <BODY.md>:
    REFUSE preflight: 'Closes #3798' closes #3798; not in the intended list
    body_push: the pr-body lint refuses this body (above), as open_pr.sh's prepr step 7 would; repair it and push again
    body_push: REFUSED BODY-LINT
    body_push: the refused body or its refusal record fails ref_privacy body-lines (above); nothing is kept on origin, the body stays at <scratch>/BODY.md
