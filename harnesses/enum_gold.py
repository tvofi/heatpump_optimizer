# Enumerator: D10 gold-tier rules (Home Assistant checklist tiers.json) vs the integration register's # Gold rows.
# Run from repo root: python3 <this> [tiers.json]  -- prints one rule per line with its register status.
import sys, yaml, json, re
src = open('custom_components/heatpump_optimizer/quality_scale.yaml').read()
gold = re.search(r'# Gold\n(.*?)\n  # Platinum', src, re.S).group(1)
rows = yaml.safe_load('rules:\n' + gold)['rules']
ha = json.load(open(sys.argv[1]))['gold'] if len(sys.argv) > 1 else sorted(rows)
for r in sorted(set(ha) | set(rows)):
    v = rows.get(r, 'MISSING')
    print(r, v if isinstance(v, str) else v['status'])
