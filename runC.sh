cd $HOME/trial; export TREE=$HOME/spd
while [ ! -e $HOME/done-B ]; do sleep 2; done
xargs -P 4 -I{} sh -c 'timeout 1500 python3 loop.py {} 2>>err.log || echo "FAIL {}"' < listC > C.out
