#!/bin/bash
# bash d2_late/run.sh tables|installs|null|arms|null2 [PYTHON]: from the repository's root, with the three commits fetched. One solve at a time: the times are read.
# tables, installs: every row on main, on the head before and on the head: cpu seconds, evaluations, the plan's hash and figures.
# null: houses whose plans never passed the pump's maximum before the sum rule: their price now, and the plans over the maximum met on the way.
set -u
J=$(cd "$(dirname "$0")" && pwd); PART=$1; PY=${2:-python3}; W=$(mktemp -d); mkdir -p "$J/out"; export PYTHONDONTWRITEBYTECODE=1
for t in "main 88b4b39842505cf7c2b084d1c38ee3a5de9623ee" "before ded178cfbf4693fe8a5efe4aa1b6f86ba8e72397" "head 12432522c41a5ec14a6d9f09d9547fc68b52841b" "joined 4a44a6f34277cbe03b5208247b718418bf136c6e"; do
  mkdir -p "$W/${t%% *}"; git archive "${t#* }" custom_components tests | tar x -C "$W/${t%% *}" || exit 1
done
if [ "$PART" = null ]; then
  "$PY" -W ignore "$J/n1.py" "$W/joined" "$J/out/n1.json" > "$J/out/n1.txt" 2>&1 || exit 1
  "$PY" -W ignore "$J/n3.py" "$W/head" "$J/out/n3.json" 2>&1 | tee "$J/out/null.txt"; exit "${PIPESTATUS[0]}"
fi
if [ "$PART" = arms ]; then for r in 125 173 177 621 685 693 287 h24 h30 c0 c5 c8 c15 c17; do "$PY" -W ignore "$J/arms.py" "$W/head" $r || exit 1; done 2>&1 | tee "$J/out/arms.txt"; exit "${PIPESTATUS[0]}"; fi
if [ "$PART" = null2 ]; then { "$PY" -W ignore "$J/n5.py" "$W/joined" "$J/out/n5-old.json" && "$PY" -W ignore "$J/n5.py" "$W/head" "$J/out/n5-new.json" "$J/out/n5-old.json"; } 2>&1 | tee "$J/out/null2.txt"; exit "${PIPESTATUS[0]}"; fi
if [ "$PART" = null3 ]; then { "$PY" -W ignore "$J/n5.py" "$W/joined" "$J/out/n5-old.json" > "$J/out/n5-old.txt" && "$PY" -W ignore "$J/n6.py" "$W/head" "$J/out/n6-new.json" "$J/out/n5-old.json"; } 2>&1 | tee "$J/out/null3.txt"; exit "${PIPESTATUS[0]}"; fi
# abl PYTHON GROUPS VARIANTS PART...: ablations; GROUPS of rows.py, or C for the disinfection houses, or both
if [ "$PART" = abl ]; then
  G=$3; V=$4; shift 4; N=$1; CODE=$(cat "$J/code")
  { for p in base "$@"; do
    q=${p%%@*}; mkdir -p "$W/p-$q"; FROM=$CODE; [ "$p" = main ] && FROM=381da76e7e8f303993c2fafa6b79775b8ae1e422; case $p in *@*) FROM=${p#*@}; p=${p%%@*};; esac; git archive "$FROM" custom_components tests | tar x -C "$W/p-$p" && "$PY" "$J/abl.py" "$W/p-$p" "$p" || exit 1
    case $G in *C*) "$PY" -W ignore "$J/cyc.py" "$W/p-$p" "cyc-$p" "$V" || exit 1; [ "$p" = base ] || "$PY" "$J/abltab.py" "$J/out" cyc-base "cyc-$p";; esac
    case $G in *N*) "$PY" -W ignore "$J/cyc.py" "$W/p-$p" "nul-$p" "$V" null || exit 1; [ "$p" = base ] || "$PY" "$J/abltab.py" "$J/out" nul-base "nul-$p";; esac
    case $G in *[TISXO]*) "$PY" -W ignore "$J/rows.py" "$W/p-$p" "rows-$p" "$G" "$V" || exit 1; [ "$p" = base ] || "$PY" "$J/abltab.py" "$J/out" rows-base "rows-$p";; esac
    case $G in *S*) "$PY" "$J/slabtab.py" "$J/out/rows-$p.jsonl" "$p";; esac
    if [ "$p" = new ] && [ -f "$J/out/rows-joinb.jsonl" ]; then "$PY" "$J/bits.py" "$J/out" rows-joinb rows-new; fi
  done; } 2>&1 | tee "$J/out/abl-$N.txt"; exit "${PIPESTATUS[0]}"
fi
IDS=tables; [ "$PART" = installs ] && IDS=61,125,133,173,177,183,217,223,231,271,287,297,503,621,685,693,831,833,837,841,845,847,853,855,857,861,901
for t in main before head; do "$PY" -W ignore "$J/many.py" "$W/$t" "$PART-$t" "$IDS" || exit 1; done
if [ "$PART" = installs ]; then for r in 231 271; do echo "== $r"; "$PY" -W ignore "$J/q231.py" "$W/head" $r; done > "$J/out/q231.txt" 2>&1; cat "$J/out/q231.txt"; fi
"$PY" "$J/table.py" "$J/out/$PART" | tee "$J/out/$PART.txt"; exit "${PIPESTATUS[0]}"
