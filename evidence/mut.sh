cd /root/wt
eval "$(bash .claude/hooks/session-start.sh --env-lines 2>/dev/null)"
run(){ echo "=== $1"; PYTHONPATH=tests/hastub python3 tests/doc_claims.py 2>&1 | grep -E 'FAIL|ALL .* PASSED|FAILED' | cut -c1-400; git reset -q --hard HEAD; }
git checkout -q 9ad238f10823b13f1b240be891499732e53b0713 -- docs/configuration.md; run M1-docs-revert
git checkout -q 9ad238f10823b13f1b240be891499732e53b0713 -- custom_components/heatpump_optimizer/translations/sv.json; run M2-sv-revert
sed -i 's/ and not page_has_option:/:/' tests/doc_claims.py; run M3-predicate
sed -i 's/^            walk(page, f"{flow}.{step}", False)/            pass/' tests/doc_claims.py; run M4-walk-empty
git checkout -q 9ad238f10823b13f1b240be891499732e53b0713 -- custom_components/heatpump_optimizer/strings.json; run M5-strings-revert
git checkout -q 9ad238f10823b13f1b240be891499732e53b0713 -- custom_components/heatpump_optimizer/translations/de.json; run M6-de-revert
python3 - <<'PY'
import json,re
p='custom_components/heatpump_optimizer/translations/en.json'
s=open(p).read()
s=s.replace(' With Fault hold on (the default), a fault on for 10 minutes also suspends actuation until it clears.",\n','",\n',1)
open(p,'w').write(s)
PY
git diff --stat; run M7-en-plant-section-only
sed -i 's/if len(rows) < 3:/if len(rows) < 0:/' tests/doc_claims.py; run M8-rowcount-guard-off-control
