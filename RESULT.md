# Part f (closures) of #4918, record for ciproxy-4918-663c82dd-p-f

head=663c82dd84f4ed1196b5969c27a4129339192082
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
tree=d9f2eaa8481aa7c47241194c8f4e2ab1a661f465
part=f
closure-scope case: FULL (tests/closures.json changes the gate itself)
mode: derive_closures.sh --record-only, GOLDEN_REF=dc1c212439389e7d4ab7e29e49026b847fb2b64c (merge-commit HEAD^1 stand-in), PYTHONPATH=tests/hastub

## rc lines
rc pip_install = 0
rc host_probe = 0
rc strace_present = 0
rc derive_closures = 0
rc closure_check = 0
rc no_copies = 0
info closures_json: unchanged

## FAIL lines (with the 3 lines after each)

## tail of each step with rc != 0

## tests/closures.json diff

VERDICT: PASS
