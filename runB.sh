cd $HOME/trial; export TREE=$HOME/spd
xargs -P ${3:-3} -I{} sh -c 'timeout 900 python3 day2.py {} 2>>err.log || echo "FAIL {}"' < $1 > $2
