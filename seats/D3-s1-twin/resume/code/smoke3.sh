cd @ROOT@/repo
rm -f ../work/smoke.jsonl
timeout 175 bash @ROOT@/bin/smoke2.sh 2>&1 | grep -v -e RuntimeWarn -e available | tail -30
cat ../typing.rc
tail -2 ../typing.log | cut -c1-200
