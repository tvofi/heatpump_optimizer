# stopw.sh K...: stop this seat's processes that work in the trees named (w0, c3, ...), and clean those trees
cd @TREES@
for r in 1 2; do
  for p in $(pgrep -u runner); do
    c=$(readlink /proc/$p/cwd) || continue
    for t in "$@"; do case "$c/" in @TREES@/$t/*) kill -9 $p;; esac; done
  done 2>/dev/null
  sleep 1
done
for t in "$@"; do git -C $t checkout -q -- custom_components; done
