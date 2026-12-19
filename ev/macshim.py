# Reviewer harness shim, macOS only (no /proc; ps hides environments): stands in
# for wait_descendants' /proc environ scan with the stub's own late writer -- a
# descendant is "live" for script $s while the stub named $s as its late writer
# and that writer's "$df.late" file has not appeared yet. Only the detection is
# replaced; the timeout, message, return 1 and every caller are the head's.
def shim(text):
    a = "  [ -d /proc/self ] || return 0\n"
    b = ('while [ -n "$(grep -lsaxFz -- "COVERAGE_PROCESS_START=$rc" '
         '/proc/[0-9]*/environ 2> /dev/null)" ]; do')
    assert text.count(a) == 1 and text.count(b) == 1, "shim anchors moved"
    text = text.replace(a, "")
    live = ('while [ -s "$CTR_LATE/who" ] && [ "$(cat "$CTR_LATE/who")" = "tests/$s.py" ] '
            '&& [ ! -e "$(sed -n "s/^data_file = //p" "$rc").late" ]; do')
    return text.replace(b, live)
