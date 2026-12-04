unpinned_line() { # body, site-key file; rc 0 disposed, 1 refused, 3 none owed
  local sec missing n near whole why='' top rule
  # One function, so a harness that extracts it whole still runs it.
  whole='{ s = $0; while ((i = index(s, k)) > 0) {
      b = (i == 1) ? "" : substr(s, i - 1, 1); a = substr(s, i + length(k), 1)
      if (b !~ /[A-Za-z0-9_.\/-]/ && a !~ /[A-Za-z0-9_*]/) { f = 1; exit }
      s = substr(s, i + 1) } } END { exit !f }'
  n=$(grep -c . "$2" 2>/dev/null); n=${n:-0}
  if [ "$n" -eq 0 ]; then echo "the diff adds no unpinned mutation site"; return 3; fi
  sec=$(awk '/^## /{on=($0 ~ /^## Unpinned sites[[:space:]]*$/)} on' "$1")
  if [ -z "$sec" ]; then
    near=$(grep -im1 '^## *unpinned' "$1")
    echo "$n unpinned site(s) the diff adds and no section headed exactly \`## Unpinned sites\`${near:+ (found \`$near\`)} -- give each its key and disposition"
    return 1
  fi
  missing=$(while read -r k; do awk -v k="$k" "$whole" <<<"$sec" || printf '%s; ' "$k"; done < "$2")
  [ -n "$missing" ] && why="\`## Unpinned sites\` omits: ${missing%; }"
  top=$(git rev-parse --show-toplevel 2>/dev/null)
  # Rule A: body line (outside fences) "in|from|inside `f`" + deleted/removed/no longer exists.
  rule=$(awk -v keys="$(cat "$2")" 'BEGIN { nk = split(keys, K, "\n") }
    /^[[:space:]]*(```|~~~)/ { fence = !fence; next }
    fence { next }
    tolower($0) !~ /deleted|removed|no longer exists/ { next }
    { o = $0; s = tolower(o)
      while (match(s, /(^|[^a-z])(in|from|inside) ?`[^`]+`/)) {
        t = substr(o, RSTART, RLENGTH); s = substr(s, RSTART + RLENGTH); o = substr(o, RSTART + RLENGTH)
        sub(/^[^`]*`/, "", t); sub(/`$/, "", t); sub(/:[0-9]+$/, "", t)
        for (i = 1; i <= nk; i++) { p = K[i]; sub(/ .*/, "", p); sub(/:[0-9]+$/, "", p)
          if (t != "" && (p == t || (length(p) > length(t) && substr(p, length(p) - length(t)) == "/" t)))
            out = out (out ? ", " : "") K[i] }
        if (out) { printf "rule A: %s\n", out " -- body says a site in `" t "` was deleted: " $0; out = "" } } }' "$1")
  if [ -n "$rule" ]; then
    while IFS= read -r k; do why="${why:+$why; }${k} -- repair: delete the site, or give it a killing check or a \`survivor_triage\`"; done <<<"$rule"
  fi
  # Rule B: the one drawn site of a function the body records as equivalent / all-surviving.
  rule=$(while read -r k _; do
      f=${k%%:*}; l=${k#*:}; l=${l%% *}; case "$f" in (*.py) ;; (*) continue;; esac
      [ -f "$f" ] || { [ -f "$top/$f" ] && f="$top/$f"; } || continue  # absolute, or relative to toplevel
      printf '%s %s %s\n' "$k" "$f" "$l"
    done < "$2" | awk -v body="$1" '
      function encl(f, l,   n, name) { name = ""; n = 0
        while ((getline ln < f) > 0) { if (++n > l) break
          if (match(ln, /^[ \t]*(async[ \t]+)?def[ \t]+[A-Za-z_][A-Za-z0-9_]*/)) { name = substr(ln, RSTART, RLENGTH); sub(/^.*def[ \t]+/, "", name) } }
        close(f); return name }
      { fn[NR] = encl($2, $3); cnt[$2 SUBSEP fn[NR]]++; file[NR] = $2; kk[NR] = $1; n = NR }
      END { for (i = 1; i <= n; i++) if (fn[i] != "" && cnt[file[i] SUBSEP fn[i]] == 1) print kk[i] "\t" fn[i] }' )
  while IFS=$'\t' read -r k name; do
    [ -n "$k" ] || continue
    awk -v k="$k" "$whole" <<<"$(grep -F -- "$k" <<<"$sec" | grep -i 'pinned by `\?mutation-autofix')" || continue
    awk -v nm="$name" '/^## /{on=($0 ~ /^## Unpinned sites[[:space:]]*$/)} !on && (index($0, "`" nm "`") || index($0, nm "(")) && tolower($0) ~ /equivalent|surviv/ { f = 1 } END { exit !f }' "$1" || continue
    why="${why:+$why; }rule B: $k is the one drawn site of \`$name\`, which the body records as equivalent or surviving, yet is \"pinned by mutation-autofix\" -- repair: delete the site, or give it a killing check or a \`survivor_triage\`"
  done <<<"$rule"
  if [ -n "$why" ]; then echo "$why"; return 1; fi
  echo "\`## Unpinned sites\` disposes of all $n site(s) step 6d listed"
}
