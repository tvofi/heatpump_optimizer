# bits.sh BASE_ROOT HEAD_ROOT OUT: each install on both trees, four at a time, then cmp
D=$(dirname "$0"); mkdir -p $3/b $3/n; export D O=$3
I="${I:-plain flags heat two twoblind counter nopower dhw groups cop ownsplit hybrid hybridflag valve twovalve write wood combi curve freq extheat roomsource nocool}"
for i in $I; do echo "$1 b $i"; echo "$2 n $i"; done | xargs -P4 -L1 bash -c 'timeout 280 python3 $D/bits.py $0 $2 384 > $O/$1/$2.txt 2>$O/$1/$2.err'
for i in $I; do cmp $3/b/$i.txt $3/n/$i.txt && [ $(wc -l < $3/b/$i.txt) = 783 ] && echo "$i SAME 783" || echo "$i DIFFERS OR EMPTY" ; tail -1 $3/n/$i.err | cut -c1-420; done
