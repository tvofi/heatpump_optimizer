# ciproxy-4859-e540d13d-derive result

head=084fbf91d5804c5422c76a68cd177f89a78deed3
target=e540d13d5d9fa5a1593565dce98add951037d180
main=d46b45d398089621ed95b75472d37d67034498f9
tree=d26c197cc42437396eb0a97aaf503444e4dde821

## Planned commands (rc or NOT RUN)
- structure.py rc=0 
- class_ratchet.py rc=0 CONTROL N-leaf-imports-solver refuse --broken: rc=1 (want non-zero, 'FAIL import_errors=1: store')
- closures_derive rc=0 
- closures_check rc=0 
- closures_no_copies rc=0 
- coverage_instrument rc=1 
- coverage_summary rc=1 
- mutation_table rc=0 
- prelude rc=1 
- selftests selected: <none>
- selftests rc=rc=0 (none selected)

## FAIL lines
CONTROL N-leaf-imports-solver refuse --broken: rc=1 (want non-zero, 'FAIL import_errors=1: store')

VERDICT: INCOMPLETE
