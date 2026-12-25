# ciproxy-d1m-clos-a: closures part a of batch D1

head=32ae616ba0b6417f140332b352d3b14cf1afbd12
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
tree=273ac91bb752bd1a3c0a9d13f80220bace44f195
golden_ref=638ef80fdb1f990188cb8d0341f410251e81b5bf (merge-base of head with main)

## Planned commands

- setup: cloud-setup.sh --check: OK (rc 0)
- setup: tests/host_probe.py: rc 0 (27.4 s fixed work)
- setup: strace: already installed at /usr/bin/strace, apt install not run
- tests/derive_closures.sh --single tests/entities.py --record-only --out-dir <out> (OMP/OPENBLAS/MKL=1, PYTHONPATH=tests/hastub, GOLDEN_REF=638ef80): done

## Results

tests/entities.py rc=0 seconds=3140

Recording: out/entities.py.json (closure list recorded, rc 0) and out/entities.py.out.
tests/closures.json left untouched (--record-only).

Nonzero rc: none.

## Notes

- The raw strace file (about 2.2 GB) was removed by the recorder after it parsed it; only the derived json and its output stay in this commit.
- Wall time from the driver: 3140 s. The recorder's own seconds field reads 3000.0.

VERDICT: PART-PASS
