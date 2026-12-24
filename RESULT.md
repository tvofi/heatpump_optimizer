VERDICT: FAIL tail
head=e418c45ad1fb3ca828f1c48f082181d10790b838
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
tree=db7bdaebbe0648b298a0aa6d35795d31b832834c

Planned commands, rc or NOT RUN:
- closure-no-copies rc=0
- closure-self-test rc=0
- entities rc=1
- guard_pins rc=1
- policy_lint rc=0
- class_ratchet rc=0
- fold_ledger-check rc=0
- wave-restore rc=0
- wave-check-wave-script rc=0
- wave-agreement-py rc=0
- wave-agreement-mjs rc=0
- wave-agreement-self-test rc=0
- wave-fold-ledger-self-test rc=0
- wave-fold-ledger-check rc=0
- mutation_table rc=0
- selftest-beat_jobs rc=0
- selftest-body_push rc=0
- selftest-bus rc=0
- selftest-ci_probe rc=0
- selftest-cloud_dispatch rc=0
- selftest-content_guard rc=0
- selftest-handoff_push rc=0
- selftest-origin_scan rc=0
- selftest-pr_args rc=0
- selftest-ref_privacy rc=0
- selftest-roster_edit rc=0
- selftest-roster_sync rc=0
- selftest-state_docs rc=0
- selftest-token_ledger rc=0
- selftest-app_push rc=1
- selftest-stamp rc=0
- selftest-enumerate rc=0

## entities rc=1
    last 40 lines:
    | Traceback (most recent call last):
    |   File "<box>/heatpump_optimizer/tests/entities.py", line 41, in <module>
    |     from layout import canon as _layout_canon, locate as _layout_locate, repo_path as _layout_repo_path
    | ModuleNotFoundError: No module named 'layout'

## guard_pins rc=1
    last 40 lines:
    | Traceback (most recent call last):
    |   File "<box>/heatpump_optimizer/tests/guard_pins.py", line 31, in <module>
    |     import heatpump_optimizer.legionella as legionella_mod
    |   File "<box>/heatpump_optimizer/custom_components/heatpump_optimizer/__init__.py", line 22, in <module>
    |     from homeassistant.config_entries import ConfigEntry
    | ModuleNotFoundError: No module named 'homeassistant'

## selftest-app_push rc=1
    | 232:FAIL and that prepr ran once, with no PREPR_SKIP_CODE: the fail-closed arm (b) (got '11', want '10')
    | 233-ok   and app_push judges no coverage of its own: prepr's receipt_cover does
    | 234-ok   REFUSE: --reuse with --row-only
    | 235-ok   before any prepr, gh, git, openssl or curl call
    last 40 lines:
    | ok   read-back race: the push confirms once the head becomes visible, so it succeeds
    | ok   and prints the read-back success line
    | ok   at the SECOND read (the first answered the old head)
    | ok   with the settle it spent printed, so the budget is visible
    | ok   naming the injected delay
    | ok   the token is revoked, the private directory gone, nothing leaked
    | ok   read-back never visible: it refuses
    | ok   with its OWN wording, so a race is told from a wedge
    | ok   and it is NOT reported as a refused read
    | ok   and no success line
    | ok   after the whole budget of reads and settles
    | ok   and the settles GROW: 1s then 3s (the exponential 5s/15s/45s shape at the injected scale)
    | ok   and the refusal names the real settle total, the geometric sum
    | ok   the token is revoked, the private directory gone, nothing leaked
    | ok   read-back refused: it exits non-zero
    | ok   with the refused wording, distinct from the not-visible one
    | ok   and it is NOT reported as a race
    | ok   and no success line
    | ok   the budget spent one settle and the token was revoked
    | ok   read-back transport failure (a 502 on the first read): retried with backoff and confirmed
    | ok   and prints the read-back success line
    | ok   at the SECOND read (the first answered 502)
    | ok   naming the transport detail and the first backoff step
    | ok   and no second settle: read 2 confirmed
    | ok   the token is revoked, the private directory gone, nothing leaked
    | ok   a body mismatch refuses on the FIRST read: zero retries, zero settles
    | ok   a completed read answering state=closed refuses at once (a mismatch, never retried)
    | ok   naming the state the read answered
    | ok   zero retries, zero settles: one read, no sleeping
    | ok   and no success line
    | ok   the default budget is a first read plus 3 retries, settling 5s/15s/45s (~65s of settles)
    | ok   --reuse with no receipt on origin pushes after the full prepr
    | FAIL and that prepr ran once, with no PREPR_SKIP_CODE: the fail-closed arm (b) (got '11', want '10')
    | ok   and app_push judges no coverage of its own: prepr's receipt_cover does
    | ok   REFUSE: --reuse with --row-only
    | ok   before any prepr, gh, git, openssl or curl call
    | ok   the App's push routes through prepr_receipt.py push, and no second coverage reader is left here
    | ok   app_mint.sh: MINT_ID=hpo-approver reads hpo-approver.{appid.txt,pem}, not the author's
    | ok   (null control: no MINT_ID reads hpo-author.{appid.txt,pem})
    | app_push self-test: 238 checks, 1 failed

