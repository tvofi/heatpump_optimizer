H=$(cd "$(dirname "$0")" && pwd); S="python3 $H/solves.py"
{ for t in head v1135; do for k in 0 1; do echo "scen $t $k K=$k N=2 python3 $H/scen.py"; done; done
  for i in 0 1 2 3; do echo "walks head $i X=1 python3 $H/walks.py $((80+i*60)) $((140+i*60))"; done
  for i in $(seq 10 19) $(seq 0 9); do for t in head norate; do echo "hot $t $(printf %02d $i) MODE=hot $S $((i*10)) $((i*10+10))"; done; done
  for i in 0 1 2 3; do for t in b4rule rule; do echo "bits $t $i MODE=bits $S $((10+i*8)) $((18+i*8))"; done; done
} | bash $H/jobs.sh
{ for d in 2 -10 7; do for h in no-combi no-dhw no-tank field; do for t in head v1135; do echo "$t $h $d 1"; done; done; for h in field-uniform field-tank; do echo "head $h $d 1"; done; done; } | xargs -P4 -L1 bash $H/life1.sh
touch $HOME/done-queue1
