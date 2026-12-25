# Round 4. From the repository root: bash proto/part1.sh <empty dir>. Four cores, about two hours. ROWS as in loop.sh.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PART1=1 O=$1
git show 80b110546be2e613db59dfa0233fe80ed6cfb04c:d12_no_worse/rows.json > $O/rows.json
play() { for k in 0 1 2 3; do python3 proto/loop.py $O/rows.json $k/4 $O/$1$k $2 $3 $4 $5 & done; wait; }
SIDES=$(for v in 1 2 3 4 5 6; do echo -n today@$v,part1@$v,; done | sed 's/,$//')
DMIN=0 play z today,part1 50,65 4                                 # the curve range that starts at 0, every fourth row
ALTERNATE=1 play a today,part1 50,65 1                            # every row Part 1 changes, both valves, the default range
python3 proto/judge.py list $O/z? > $O/z.json; python3 proto/judge.py list $O/a? > $O/a.json
DMIN=0 play y $SIDES 50,65 4 $O/z.json                            # six more solves a side for every case over the limit
play b $SIDES 50,65 1 $O/a.json
