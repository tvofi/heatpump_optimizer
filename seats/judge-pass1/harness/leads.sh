#!/bin/bash
# Judge pass 1: the leads of NOTES.md that carry no number. run from the repository root of a clean baseline copy.
echo "RESULT config_md_names_removed_package=$(grep -c 'tuya_heat_pump' docs/configuration.md) lines: $(grep -n 'tuya_heat_pump' docs/configuration.md | cut -c1-160 | head -3)"
PYTHONPATH=tests/hastub timeout 100 python3 dev/audit/harnesses/k1725_blas_kernel_gap.py > /tmp/judgepd/k1725.out 2>&1; echo "RESULT k1725_rc=$? $(tail -1 /tmp/judgepd/k1725.out | cut -c1-160)"; grep -n k1725 .github/workflows/kernel-points.yml | head -3
