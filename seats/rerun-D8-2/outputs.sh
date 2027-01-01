set -u
B=dev/audit/rounds/round13/D8
for h in s3/m4_defaults s3/m5_gate_reads s3-twin/d8_s3_observed_cop s3-twin/d8_s3_ecl110_displace s3-twin/d8_s3_raw_float s3-twin/d8_s3_card_gate; do
  echo "=== $h"; PYTHONPATH=tests/hastub python3 $B/$h.py 2>&1
done
echo "=== matrix"; PYTHONPATH=tests/hastub python3 $B/s3-twin/d8_s3_matrix.py --dump-json "$HOME/work/matrix.json" 2>&1
echo OUTPUTS-DONE
