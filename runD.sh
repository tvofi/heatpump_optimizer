cd $HOME/trial; export TREE=$HOME/spd
xargs -P 4 -I{} sh -c 'timeout 1500 python3 loop2.py {} 2>>err.log || echo "FAIL {}"' < listD > D.out
