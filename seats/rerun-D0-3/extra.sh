PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3-twin/finding_neg_refill_price.py > "$HOME/work/D0-s3-71-retake.out" 2>&1
PYTHONPATH=tests/hastub python3 tools/audit/regret_oracle.py grid --repo . --plane price-weather > "$HOME/work/D0-s3-73-grid.out" 2>&1
