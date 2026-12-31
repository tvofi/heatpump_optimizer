cd ~/h; T=~/w/$1
(timeout 200 python3 stale.py $T walk 0 170; timeout 60 python3 stale.py $T hidden ~/out/configs.json; timeout 60 python3 stale.py $T aba) > ~/out/st-$1-a.txt 2>&1 &
(timeout 200 python3 stale.py $T opcodes; timeout 90 python3 stale.py $T threads 45) > ~/out/st-$1-b.txt 2>&1 & wait
