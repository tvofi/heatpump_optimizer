cd ~/h; export PYTHONHASHSEED=0
f(){ valgrind --tool=callgrind --callgrind-out-file=/dev/null python3 ins.py ~/w/$1 $2 $3 2>&1 | sed -n 's/.*Collected : //p'; }
one(){ a=$(f $1 $2 2); b=$(f $1 $2 14); echo "$1 $2 per-build-and-24-steps $(( (b-a)/12 ))"; }
for k in radiators2z groups4; do for t in base head; do one $t $k & done; done; wait
