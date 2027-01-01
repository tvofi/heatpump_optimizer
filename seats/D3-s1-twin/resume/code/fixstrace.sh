cd @BOX@/fix/deb || exit 1
apt-get download libunwind8 2>&1 | tail -1
for d in libunwind8*.deb; do dpkg -x "$d" x; done
mkdir -p ../lib/strace; cp x/usr/bin/strace ../lib/strace/strace; cp -P $(find x -name "libunwind*.so*") ../lib/strace/
cat > ../bin/strace <<'S'
#!/bin/sh
exec env LD_LIBRARY_PATH=@BOX@/fix/lib/strace @BOX@/fix/lib/strace/strace -E LD_LIBRARY_PATH "$@"
S
chmod +x ../bin/strace; LD_LIBRARY_PATH=../lib/strace ldd ../lib/strace/strace | grep -i "not found"
../bin/strace -V | head -1; ../bin/strace -f -e trace=openat -o ../tmp/st.txt sh -c 'env | grep LD_LIB; true'; echo "rc=$? lines $(wc -l < ../tmp/st.txt)"
sed -n 225,300p ../repo/tests/closure.py; grep -n '"strace"\|which(' ../repo/tests/closure.py
ps -eo pid,user,ni,etimes,args | grep "@BOX@/fix" | grep -v grep | cut -c1-140
tail -4 @ROOT@/work/logs/drain.log; date -u
