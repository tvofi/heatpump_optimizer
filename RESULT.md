# RESULT: batchc-18316ac1-r-closures

head=18316ac139aae34ba22847e37cf577de8c60dd02
target=18316ac139aae34ba22847e37cf577de8c60dd02
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
tree=ad05c1d9e6395a1ff173a6980417b41210d36017

derive_closures rc=0 (4782 s, logs/000.log)
closure-check rc=1 (0 s, logs/001.log)

    UNDER-SCOPED: tests/finite_boundary.py really reads 4 file(s) the committed closure does not list:
    custom_components/heatpump_optimizer/translations/en.json
    tests/hastub/homeassistant/components/diagnostics.py
    tests/hastub/homeassistant/helpers/service.py
    UNDER-SCOPED: tests/structure.py really reads 2 file(s) the committed closure does not list:
    custom_components/heatpump_optimizer/entry_tasks.py
    custom_components/heatpump_optimizer/worker_pipe.py
    UNDER-SCOPED: tests/typing_ruler.py really reads 2 file(s) the committed closure does not list:
    UNDER-SCOPED: tests/typing_ruler.py really reads 2 file(s) the committed closure does not list:
    custom_components/heatpump_optimizer/entry_tasks.py
    custom_components/heatpump_optimizer/worker_pipe.py
    note: tests/validate.py lists 6 file(s) this run did not touch (safe: over-scoped)
NOTE the plan names no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: closure-check rc=1: UNDER-SCOPED: tests/finite_boundary.py really reads 4 file(s) the committed closure does not list:
VERDICT: INCOMPLETE
