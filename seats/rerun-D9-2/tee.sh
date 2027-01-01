# tee.sh <name> <command line>: run once, keep the output; an identical command line later replays it.
k=$HOME/work/d92/$(printf '%s' "$2" | sha1sum | cut -c1-12)
if [ ! -f $k.rc ]; then bash -c "$2" > $k.out 2> $k.err; echo $? > $k.rc; printf '%s %s\n' "$1" "$2" > $k.cmd; fi
cat $k.out; cat $k.err >&2; exit $(cat $k.rc)
