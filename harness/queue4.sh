H=$(cd "$(dirname "$0")" && pwd); while [ ! -e $HOME/done-queue3 ]; do sleep 5; done
for i in $(seq 0 19); do echo "hot noblock $(printf %02d $i) MODE=hot python3 $H/solves.py $((i*10)) $((i*10+10))"; done | bash $H/jobs.sh; touch $HOME/done-queue4
