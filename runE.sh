cd $HOME/trial; export TREE=$HOME/spd
xargs -P 4 -I{} sh -c 'timeout 1500 python3 loop_2d.py {} 2>>err.log || echo "FAIL {}"' < listE > E.out
