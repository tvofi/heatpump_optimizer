# From the repository root: bash proto/loop.sh <empty dir>. Four cores, about 45 minutes; rows.json is d12_no_worse/rows.json at 80b11054.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 O=$1
git show 80b110546be2e613db59dfa0233fe80ed6cfb04c:d12_no_worse/rows.json > $O/rows.json
play() { for k in 0 1 2 3; do python3 proto/loop.py $O/rows.json $k/4 $O/$1$k $2 $3 $4 $5 & done; wait; }
play s today,null,stop,rail,told,off 50,65 9
play h today,hold 50,65 9            # hold is Part 1
play w today,hold 65,50 10
python3 proto/judge.py list $O/s? > $O/cases.json
play r $(for r in today stop rail told; do echo -n $r@1,$r@2,$r@3,; done | sed 's/,$//') 50,65 9 $O/cases.json
for x in s h w; do python3 proto/tally.py $O/$x?; done; python3 proto/judge.py $O/s? $O/r?
