#!/bin/bash
# sandbox.sh CLONE TIMEOUT CMD...: run CMD at CLONE with no network, a private pid space, a read-only
# host file system, a private HOME and TMPDIR and no credential in the environment. The tools driven
# here push, approve and delete; a mutated guard must reach nothing but its clone.
set -u
clone=$(cd "$1" && pwd); lim=$2; shift 2
if [ "${HPO_SBX:-}" != in ]; then
  exec env -i HPO_SBX=in PATH="$PATH" LANG=C.UTF-8 TERM=dumb SBX_LIM="$lim" SBX_CLONE="$clone" CI=true USER=runner LOGNAME=runner \
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
    unshare -mnpf --mount-proc --kill-child "$BASH" "$0" "$clone" "$lim" "$@"
fi
mount --bind "$clone" "$clone" || exit 97
mount -t tmpfs -o size=3g tmpfs /tmp || exit 97
mount -o remount,ro,bind / || exit 97
python3 -I - <<'P' || exit 97
import fcntl, socket, struct
s = socket.socket(); r = struct.pack('16sh', b'lo', 0x41); fcntl.ioctl(s, 0x8914, r)
P
mkdir -p /tmp/runner /tmp/rt; export HOME=/tmp/runner TMPDIR=/tmp RUNNER_TEMP=/tmp/rt GITHUB_WORKSPACE="$clone"
git config --global user.name "CI Runner"; git config --global user.email ci@example.invalid
git config --global --add safe.directory '*'
cd "$clone" && exec timeout -k 5 "$lim" "$@"
