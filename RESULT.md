INCOMPLETE
Live review of R13-SEAM-HOLD-LEDGER at fc364c14c2fa5af9d7c5e3237999941c4bd63f77, base ad56d666dcfd815021a599bba2f012cc72a61c25.

Open, blocking: F1 and F2 in FOUND.tsv. Both are one rule: what the record says was last written has to be what the entity was last told, after a restart and after a failed send too.

To run a probe: from the root of a tree, `PYTHONPATH=tests/hastub python3 <this folder>/p2_same_stands.py`. It prints one line per entity left displaced and a RESULT line. rig.py is the finder's (D16-s3).
