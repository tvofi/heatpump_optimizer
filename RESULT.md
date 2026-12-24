VERDICT: PASS
head=9033feddf21fa6bd98c722fcf04b669869e7abe8
target=9033feddf21fa6bd98c722fcf04b669869e7abe8
main=b669484abf32c74ee2fb01b441fda0407ac87a36
tree=d3dda5e7e3381dc16e30e2decc31f6ed2aad808d
derive_closures rc=0
closure-check rc=0
harness_headers rc=0
merged-head=beb362ad547bef1ad34c63227544bbfef6ff224e (origin/main merged in, not pushed)
harness_headers.py closure recorded by derive: yes
derive variant: full (no --scripts-from; scope case not determinable from the locate report)
Commands run: derive, closure check, harness_headers. harness_headers ran twice: the first run used python3 -I, which ignores PYTHONPATH and failed with ModuleNotFoundError homeassistant; the re-run with the brief's form passed (119 checks).
Note: the derive and closure check are in tests.yml, not ci.yml; no workflow invokes harness_headers.py.
