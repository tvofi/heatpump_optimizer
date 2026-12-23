#!/bin/bash
# box.sh <patchdir|-> <timeout-s> <cmd...>: run cmd in a fresh overlay of the clone; no network, read-only root, no credentials
P=$1; T=$2; shift 2
exec unshare -m -p -n -f --mount-proc bash -c '
P=$1; T=$2; shift 2
mount --make-rprivate /; mkdir -p /mnt/box
mount -t tmpfs tmpfs /mnt/box; mkdir -p /mnt/box/{u,w,t,tmp,home}
if [ "$P" != - ]; then mkdir -p /mnt/box/p; cp -a "$P/." /mnt/box/p/; fi
mount -t overlay overlay -o lowerdir="${CLONE:-/root/mut/clone}",upperdir=/mnt/box/u,workdir=/mnt/box/w /mnt/box/t || exit 97
[ "$P" = - ] || cp -a /mnt/box/p/. /mnt/box/t/
mount --bind /mnt/box/tmp /tmp; chmod 1777 /tmp
mount -o remount,ro,bind / || exit 97
python3 -c "import fcntl,socket,struct;s=socket.socket();fcntl.ioctl(s,0x8914,struct.pack(\"16sH14x\",b\"lo\",0x41))"
cd /mnt/box/t
env -i PATH=/root/venv-ci/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:$NODEDIR HOME=/mnt/box/home TMPDIR=/tmp LANG=C.UTF-8 PYTHONPATH=tests/hastub PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 HPO_PLANDATA=/mnt/box/home/plandata timeout -k 5 "$T" "$@"
rc=$?; exit $rc
' _ "$P" "$T" "$@"
