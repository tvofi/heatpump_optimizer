#!/bin/bash
# sandbox.sh CLONE TIMEOUT CMD...: run CMD in CLONE with no network, a private pid space, a read-only host
# file system, a private /home and /tmp and no credential in the environment. The tools driven here push,
# approve and delete; a mutated guard must reach nothing but its clone. The clone stands where a hosted
# runner's checkout stands, since several self-tests judge the account and home names they run under.
set -u
clone=$(cd "$1" && pwd); lim=$2; shift 2
if [ "${HPO_SBX:-}" != in ]; then
  exec env -i HPO_SBX=in PATH="$PATH" LANG=C.UTF-8 TERM=dumb CI=true NODE_OPTIONS=--max-old-space-size=7000 USER=runner LOGNAME=runner \
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
    unshare -mnpf --mount-proc --kill-child "$BASH" "$0" "$clone" "$lim" "$@"
fi
mount --bind "$clone" "$clone" || exit 97
mount -t tmpfs -o size=3g tmpfs /tmp && mount -t tmpfs -o size=2g tmpfs /home || exit 97
ws=/home/runner/work/heatpump_optimizer/heatpump_optimizer; mkdir -p "$ws" && mount --bind "$clone" "$ws" || exit 97
mount -o remount,ro,bind / || exit 97
python3 -I - <<'P' || exit 97
import fcntl, socket, struct
s = socket.socket(); fcntl.ioctl(s, 0x8914, struct.pack('16sh', b'lo', 0x41))
P
mkdir -p /home/runner/work/_temp; export HOME=/home/runner TMPDIR=/tmp RUNNER_TEMP=/home/runner/work/_temp GITHUB_WORKSPACE="$ws"
cd / && git config --global user.name "CI Runner"; git config --global user.email ci@example.invalid
git config --global --add safe.directory '*'
# pid 1 reaps orphans, as a host's init does: a killed grandchild left a zombie still answers `kill -0`
cd "$ws" && exec python3 -I -c '
import os, sys
p = os.fork()
if not p: os.execvp("timeout", ["timeout", "-k", "5", *sys.argv[1:]])
while True:
    q, st = os.wait()
    if q == p: os._exit(os.waitstatus_to_exitcode(st) & 255)
' "$lim" "$@"
