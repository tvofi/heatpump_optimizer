# second machine: stop this seat's own processes only (those working in its own trees)
cd @SECOND@
for r in 1 2; do for p in $(pgrep -u hpo); do case "$(readlink /proc/$p/cwd)/" in @SECOND@/w[0-9]*/*) kill -9 $p;; esac; done; sleep 1; done
for k in 0 1 2 3 4 5 6 7; do git -C w$k checkout -q -- custom_components; done
