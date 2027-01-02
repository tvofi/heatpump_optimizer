cd $HOME/trial; export TREE=$HOME/spd
while [ ! -e $HOME/done-E ]; do sleep 2; done
: > F.out
for a in "3 cool winter_cold" "8 cool winter_cold" "32 cool winter_cold" "3 mixed shoulder" "8 mixed shoulder" "32 mixed shoulder" "3 cool winter_cold uas=first split=ua" "8 cool winter_cold uas=first split=ua" "32 cool winter_cold uas=first split=ua" "32 mixed shoulder uas=first split=ua"; do timeout 600 python3 day2.py $a >> F.out 2>>err.log || echo "FAIL $a" >> F.out; done
