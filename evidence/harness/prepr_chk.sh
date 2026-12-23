# usage: prepr_chk.sh <name> <replacement for ${SECONDS}/$SECONDS in summary_end's elapsed>
SM=$(mktemp -d); sfn=$(cat $HOME/rv/fns.sh)
[ "$1" = NULL ] || sfn=$(python3 -c "import re,sys;s=open('$HOME/rv/fns.sh').read();a,b=s.split('summary_end()');n=re.sub(r'elapsed=\\$\{?SECONDS\}?s',sys.argv[1],b);assert n!=b;print(a+'summary_end()'+n)" "$2") || { echo "$1 UNMEASURED"; exit; }
st(){ [ "$1" = "$2" ] && echo "  ok ${3:0:70}" || { echo "  FAIL ${3:0:70}"; F=1; }; }
F=0; . $HOME/rv/blk.sh; [ $F = 0 ] && v=SURVIVED || v=KILLED; echo "$v prepr_$1 t=$t after=$after"
