# Pre-PR Receipt: `prepr-r12-owner-class-ratchet-gaps`

- Target commit: `19eec901f69757f315f20889150bfdb6e1d94db9` (`origin/handoff/r12-owner-class-ratchet-gaps`)
- Body source: `cc6980f26a84a792e58853ec0bbca98b88a1ac89:BODY.md` (`origin/handoff-body/r12-owner-class-ratchet-gaps`)
- Command: `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>`
- `rc=1`
- Receipt ref: `none` (`skip receipt rc=1, so none written`; verified absent on `origin` for `refs/prepr-receipts/19eec901f69757f315f20889150bfdb6e1d94db9*` and `refs/prepr-receipts/48b280511ea058cdac4bcd6e57fda87fce208ae0*`)

## PRE-PR Summary Line

```
PRE-PR: 19eec901f69757f315f20889150bfdb6e1d94db9 000000000001000000000000000000 rc=1 elapsed=2126s; full log: /tmp/prepr-log.qu7KWKn6 (PREPR_VERBOSE=1 prints it on stdout)
```

## Verbatim Failure Lines

```
  REFUSE   agreement lane         [47s] AGREEMENT REFUSED: one concept, readers that disagree or a grammar written twice and unregistered
```

Direct `agreement_py.py` + `agreement.mjs` output on `19eec901f69757f315f20889150bfdb6e1d94db9`:

```
  UNREGISTERED  "[A-Za-z_][A-Za-z0-9_]*" in .claude/workflows/policy_lint.mjs, tools/audit/classes/p7_dst_compare.py
RESULT divergent=0 unregistered=1 dead=0 refused=0 seconds=21.1
AGREEMENT REFUSED: one concept, readers that disagree or a grammar written twice and unregistered
```

All other steps passed or skipped per `PREPR_SKIP_CLOSURES=1` (`policy_lint`, `mutants`, `field coverage`, `ci predict`, `merged structure`, `pr-body`, `figures`, `carry` all `ok`).
