set -e
cd "$(dirname "$0")"; export PYTHONPATH=/home/user/heatpump_optimizer/tools/audit/seat
echo '{"critical_path":[],"summary":{"closure":"2026-11-16T11:12:00Z"},"groups":{"G":{"finish":"2026-11-10T00:00:00Z","start":"2026-11-01T00:00:00Z"}}}' > plan.json
echo '[{"group":"G","resume":{"stage":"in-progress"}}]' > roster.json
echo '[{"title":"G"}]' > prs.json; : > rows.tsv; : > fired.txt
for v in base head; do for ack in "2026-11-05T06:31Z CLOSURE accept owner ruled" "2026-11-05T06:31Z CLOSURE accept value=2026-11-14T14:51:00Z owner ruled" "2026-11-05T06:31Z CLOSURE accept value=2026-11-16T11:12:00Z owner ruled"; do
  echo '{"summary":{"closure":"2026-11-14T14:51:00Z"},"groups":{"G":{"finish":"2026-11-10T00:00:00Z"}}}' > base.json
  echo "$ack" > acks.txt
  echo "== $v | $ack"
  python3 ${v}_sg.py --plan plan.json --baseline base.json --acks acks.txt --roster roster.json --open-prs prs.json --handoff-rows rows.tsv --fired fired.txt --now 2026-11-12T12:00:00Z | sed 's/ -> ack:.*//'
done; done
