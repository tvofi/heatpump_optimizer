rm -f ~/out/eq-*; for t in base head; do for s in 0 1; do timeout 200 python3 equal.py ~/w/$t ~/out/configs.json $s 2 400 > ~/out/eq-$t-$s.txt 2> ~/out/eq-$t-$s.err & done; done; wait
for t in base head; do cat ~/out/eq-$t-?.txt | sort > ~/out/eq-$t.txt; done
wc -l ~/out/eq-base.txt ~/out/eq-head.txt; cmp ~/out/eq-base.txt ~/out/eq-head.txt && echo IDENTICAL; awk '{split($1,a,"/");c[a[1]" "$2]++}END{for(k in c)print k,c[k]}' ~/out/eq-head.txt|sort; grep ' exc ' ~/out/eq-head.txt | head -5; tail -c 600 ~/out/eq-*.err
