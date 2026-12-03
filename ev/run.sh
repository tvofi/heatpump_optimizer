#!/bin/bash
set -u
H=2062f290fe23e643e87c3f972689c675a112742a; MB=1951a954a9f008194ce10c6b527b8447c436ec71
R=/home/user/heatpump_optimizer; L=$HOME/rev
mk(){ rm -rf $L/$1; mkdir -p $L/$1; git -C $R archive $H | tar -x -C $L/$1; }
# head
mk head; ( cd $L/head && PYTHONPATH=tests/hastub timeout 900 python3 tests/features_surface.py > $L/fs_head.log 2>&1; echo "rc=$?" >> $L/fs_head.log ) &
# mutant: services.py from main merge-base
mk msvc; git -C $R show $MB:custom_components/heatpump_optimizer/services.py > $L/msvc/custom_components/heatpump_optimizer/services.py
( cd $L/msvc && PYTHONPATH=tests/hastub timeout 900 python3 tests/features_surface.py > $L/fs_msvc.log 2>&1; echo "rc=$?" >> $L/fs_msvc.log ) &
wait
echo DONE > $L/py.done
