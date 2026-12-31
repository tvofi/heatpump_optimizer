# hook_lines.sh, sourced: what .claude/hooks/session-start.sh gains. Called last in env_lines, and in report() on every path (OK, EXPORTED, n/a).
seat_name_lines() { # <seats.py>: the four variables with this session's hash, over whatever name is set; nothing in a clone that is no seat's
  local mail=70032254+tvofi@users.noreply.github.com base n
  [ -d "${HPO_PREFIX:-/opt/hpo}/venv-ci" ] || [ "$(git config user.email)" = "$mail" ] || return 0
  base=${GIT_AUTHOR_NAME:-$(git config user.name)}; base=${base%% *}
  case $base in tvofi|hpo-fixer) ;; *) base=hpo-fixer ;; esac  # a runner's default name is no seat's
  n=$(python3 -I "$1" name "$base") || return 0
  printf 'export GIT_AUTHOR_NAME=%q GIT_COMMITTER_NAME=%q GIT_AUTHOR_EMAIL=%q GIT_COMMITTER_EMAIL=%q\n' "$n" "$n" "$mail" "$mail"
}
