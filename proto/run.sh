# From the repository root: bash proto/run.sh <empty dir>. Four cores, about two minutes.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 O=$1
one() { python3 proto/pump.py $1 $2 $O > $O/$1.$2.txt; }; export -f one
names=$(for v in open shut; do for z in 2z 1z; do for h in hot mild cool; do echo $v-$z-$h; done; done; done)
for n in $names; do echo $n on; done | xargs -P4 -L1 bash -c 'one $0 $1'
for l in today 21.5 22.5; do for n in $names; do echo $n $l; done; done | xargs -P4 -L1 bash -c 'one $0 $1'
python3 proto/rail.py $O > $O/rail.out
for k in 0 1 2 3; do python3 proto/plant.py $O $k > $O/plant.$k & done; wait
sort -u $O/plant.? > $O/plant.out; python3 proto/count.py $O/plant.out
