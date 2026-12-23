Fix review: merge 49134d9ef69d365c8ce0cfa81cf5316574df1843

Round 2, delta review from `ec43ace2da037b5023fcce82a8ddd1fffd70389c`. The delta is one line in `.github/workflows/release.yml` and a self-test row in `tools/release/stamp.py`. The head is level with main. pending-ci: gate

## Earlier finding

1. **Resolved: a failed release read is retried again.** I drove the publish step with the same stub `gh` as in round 1 (ev/publish-step.txt):
   - both assets listed: exit 0 after 1 read, published
   - first read fails, then both listed: exit 0 after 2 reads, published (at the reviewed head: exit 1 after 1 read, not published)
   - ZIP listed without its bundle: exit 1 after 5 reads, not published, so the new refusal still holds

   `stamp.py --self-test` passes at this head. With the fallback taken out of the workflow it fails on the new row, `a failed first read is read again, then published`, and on no other. (ev/stamp-self-test.txt)

The rest of round 1 stands: the delta touches no permission, no attestation step and no step order.

## Notes

- Note: first-live-run: still open from round 1. The ZIP attestation and the bundle upload can only be proved by the next real release: read back both assets on it and run `gh attestation verify` on the ZIP. Carry: R12-CLOSEOUT-CLEANUP

## Not run

- `tests/entities.py` and the full gate: not run. pending-ci: gate

RESULT publish_after_one_failed_read_head=1
RESULT surviving_mutants=0
