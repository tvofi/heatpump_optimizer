# batch C nightly-ha record
head=2d960d090165f03f968d9f9980b2b1939ec28733
target=ci nightly-ha local driver
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
tree=9afb140c21a47f7fc49fa7d8ea9941c31ab35f8a
libturbojpeg installed
venv version check: 2026.12.3
scipy/threadpoolctl: ok 1.18.1
## commands
apt-update rc=0 seconds=3
apt-libturbojpeg rc=0 seconds=3
floor-2025.6.0 rc=2 seconds=14
stable-2026.12.3 rc=1 seconds=1600
## FAIL lines (with 3 after, then tail)
### stable-2026.12.3.log
    | 5:  FAIL run:driver_reported  [no result after 1500.0s]
## a4 and blocking control lines
VERDICT: PROVISIONAL-RC
