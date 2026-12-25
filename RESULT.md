VERDICT: FAIL
# ciproxy-cardbatch-caff9e3d-py

head=caff9e3db1200d116c13d0e46c4c9e575c172df8
main=0e6d4a5b3dc46736cc1c44fd2aa97953acb7012c

Reason: ci_ratchet.py --metrics-dir <empty> rc=1, fail closed: 'no push metrics in <tmpdir>; the emitters the gate and its instruments carry did not run'. Per the brief, the empty directory measures only archscore.*, so this is the recorded outcome, not a setup fault.

features_surface rc=0 seconds=72
features_model rc=0 seconds=134
doc_claims rc=0 seconds=365
structure rc=0 seconds=172 (bare run; the first attempt with --history was refused by argparse rc=2 and is not a finding; the brief names no flag)
class_ratchet rc=0 seconds=74
ci_ratchet_self_test rc=0 seconds=0
ci_ratchet rc=1 seconds=43

Full logs: logs/ (host paths replaced with placeholders).

VERDICT: FAIL
