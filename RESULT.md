# RESULT: ciproxy-rec-4ef3fe42-entities

head=4ef3fe42486c2c7b323f8f04929d6498e7872b9f
tests/entities.py rc=NOT-RUN
setup: ok (layout and homeassistant import under tests/hastub)
strace: present
recording: stopped at orchestrator STOP (batch B head moved to c40a9ce5); no RAW JSON was written, so no closure-recordings/ folder is published

VERDICT: NOT RUN
reason: the closure recording (derive_closures.sh --single tests/entities.py --record-only) started 18:58 UTC and was stopped partway through, before it wrote its JSON.

DONE
