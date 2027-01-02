#!/bin/bash
# usage: nightly_ha_local.sh <HA version> [tests/nightly_ha.py arguments]
#
# Runs tests/nightly_ha.py where no Docker daemon can pull the Home Assistant
# image (a cloud seat: Docker Hub answers 429, ghcr's blob host is refused by
# the proxy). A shim named `docker` takes the `docker run` argv nightly_ha.py
# builds (docker_command) and runs its python3 entrypoint in a private mount
# namespace instead. It gets the same /config and /opt/hpo bind mounts, the
# --add-host entries in a bind-mounted /etc/hosts and the -e variables over an
# emptied environment. A container inherits none of the host's, and the
# host's SSL_CERT_FILE would hide the CA the driver appends to certifi.
# The interpreter is a venv holding homeassistant==<version> under the
# wheel's own package_constraints.txt, plus the manifest's requirements.
#
# What it is not: the image. The interpreter is the host's python3.13, not
# the image's, and --cap-add is dropped, so hb:positive_control's py-spy
# sampler arm fails here at every head (no ptrace grant); read the a*/plan
# checks, not the run's overall exit. Needs root (unshare -m, mount --bind).
#
# HPO_NIGHTLY_HA_VENV overrides the venv directory.
#   nightly_ha_local.sh --self-test   the refusals and the docker shim, offline over stubs; nothing is installed or mounted
set -euo pipefail
self_test() {
  local w self n=0 bad=0 rc out
  self=$(cd "$(dirname "$0")" && pwd)/$(basename "$0"); w=$(mktemp -d); mkdir "$w/bin" "$w/src" "$w/dst"
  ck() { n=$((n + 1)); if [ "$2" = "$3" ]; then echo "  ok   $1"; else bad=$((bad + 1)); echo "  FAIL $1: $2, not $3"; fi; }
  has() { if grep -qF -- "$2" <<< "$1"; then echo yes; else echo no; fi; }
  printf '#!/bin/bash\necho 1000\n' > "$w/bin/id"
  printf '#!/bin/bash\nprintf "%%s\\n" "$@"\n' > "$w/bin/unshare"
  # the shim as the run below writes it
  sed -n "/^cat > .*docker. <<'SHIM'\$/,/^SHIM\$/p" "$self" | sed '1d;$d' > "$w/bin/docker"; chmod +x "$w"/bin/*
  rc=0; bash "$self" > /dev/null 2>&1 || rc=$?; ck "no version is refused" "$rc" 2
  rc=0; out=$(PATH="$w/bin:$PATH" bash "$self" 2026.1.0 2>&1) || rc=$?
  ck "a user who is not root is refused by name" "$rc $(has "$out" 'REFUSE needs root')" "2 yes"
  rc=0; out=$("$w/bin/docker" pull x 2>&1) || rc=$?; ck "the shim refuses any other docker command" "$rc" 2
  out=$(PATH="$w/bin:$PATH" "$w/bin/docker" run --rm --add-host a.example:127.0.0.9 -e K=v -v "$w/src:$w/dst:ro" --entrypoint python3 image driver.py --flag)
  ck "the shim binds the mount" "$(has "$out" "mount --bind '$w/src' '$w/dst';")" yes
  ck "the shim empties the environment and passes -e on" "$(has "$out" 'exec env -i') $(has "$out" ' K=v ')" "yes yes"
  ck "the shim hands on the arguments after the image" "$(tail -n 2 <<< "$out" | paste -sd' ' -)" "driver.py --flag"
  out=$(sed -n "s/^mount --bind '\([^']*\)' \/etc\/hosts;.*/\1/p" <<< "$out")
  ck "the shim writes the --add-host entry" "$(tail -n 1 "$out")" "127.0.0.9 a.example"
  rm -f "$out"; rm -rf "${w:?}"
  echo "nightly_ha_local self-test: $n checks, $bad failed"
  [ "$bad" = 0 ]
}
if [ "${1:-}" = --self-test ]; then self_test; exit; fi
[ $# -ge 1 ] || { sed -n '2p' "$0"; exit 2; }
version=$1; shift
[ "$(id -u)" = 0 ] || { echo "nightly_ha_local: REFUSE needs root for unshare -m" >&2; exit 2; }
repo=$(git rev-parse --show-toplevel)
venv=${HPO_NIGHTLY_HA_VENV:-$HOME/.cache/hpo/nightly-ha-$version}
py=$venv/bin/python
if ! "$py" -c 'import sys, homeassistant.const as c; sys.exit(c.__version__ != sys.argv[1])' "$version" 2>/dev/null; then
  uv venv -q -p python3.13 "$venv"
  uv pip install -q -p "$py" "homeassistant==$version"
  constraints=$("$py" -c 'import homeassistant, os; print(os.path.join(os.path.dirname(homeassistant.__file__), "package_constraints.txt"))')
  reqs=$(python3 -c 'import json, sys; print("\n".join(json.load(open(sys.argv[1]))["requirements"]))' \
    "$repo/custom_components/heatpump_optimizer/manifest.json")
  # shellcheck disable=SC2086
  uv pip install -q -p "$py" -c "$constraints" $reqs
fi
# aiodns releases that call pycares 4's query API break under pycares 5, which
# the constraints file leaves unpinned; the image ships a matching pair.
"$py" -c 'import inspect, aiodns, pycares, sys; sys.exit("ares_query_a_result" in inspect.getsource(aiodns) and not hasattr(pycares, "ares_query_a_result"))' \
  || uv pip install -q -p "$py" "pycares<5"
# What the image ships and HA's runtime pip would add at boot, which env -i
# leaves without the network settings: the requirements of every integration
# homeassistant.bootstrap names, closed over dependencies and
# after_dependencies, and of the totp and notify MFA modules.
boot=$("$py" - "$repo/custom_components/heatpump_optimizer/manifest.json" <<'PY'
import importlib.metadata as md, json, os, re, sys
import homeassistant
import homeassistant.auth.mfa_modules.notify as notify
import homeassistant.auth.mfa_modules.totp as totp
import homeassistant.bootstrap as bootstrap

own = json.load(open(sys.argv[1]))
todo = set(own.get("dependencies", ())) | set(own.get("after_dependencies", ()))
todo |= set().union(*(v for v in vars(bootstrap).values()
                      if isinstance(v, (set, frozenset)) and all(isinstance(x, str) for x in v)))
components = os.path.join(os.path.dirname(homeassistant.__file__), "components")
seen, reqs = set(), set(totp.REQUIREMENTS) | set(notify.REQUIREMENTS)
while todo:
    domain = todo.pop()
    seen.add(domain)
    path = os.path.join(components, domain, "manifest.json")
    if os.path.exists(path):
        manifest = json.load(open(path))
        reqs |= set(manifest.get("requirements", ()))
        todo |= (set(manifest.get("dependencies", ())) | set(manifest.get("after_dependencies", ()))) - seen
missing = []
for req in sorted(reqs):
    name = re.split(r"[<>=!~;\[\s]", req, 1)[0]
    try:
        md.version(name)
    except md.PackageNotFoundError:
        missing.append(req)
print("\n".join(missing))
PY
)
if [ -n "$boot" ]; then
  constraints=$("$py" -c 'import homeassistant, os; print(os.path.join(os.path.dirname(homeassistant.__file__), "package_constraints.txt"))')
  # shellcheck disable=SC2086
  uv pip install -q -p "$py" -c "$constraints" $boot
fi

shim=$(mktemp -d)
trap 'rm -rf "$shim"' EXIT
cat > "$shim/docker" <<'SHIM'
#!/bin/bash
[ "$1" = run ] || { echo "nightly_ha_local shim: only 'docker run' is emulated" >&2; exit 2; }
shift; mounts=(); envs=(); hosts=()
while [ $# -gt 0 ]; do case $1 in
  --rm) shift ;;
  --add-host) hosts+=("$2"); shift 2 ;;
  -e) envs+=("$2"); shift 2 ;;
  -v) mounts+=("$2"); shift 2 ;;
  --cap-add|--entrypoint) shift 2 ;;
  *) break ;;
esac; done
shift  # the image
etc_hosts=$(mktemp); cp /etc/hosts "$etc_hosts"
for h in ${hosts[@]+"${hosts[@]}"}; do echo "${h#*:} ${h%%:*}" >> "$etc_hosts"; done
script="mount --bind '$etc_hosts' /etc/hosts;"
for m in ${mounts[@]+"${mounts[@]}"}; do
  src=${m%%:*}; rest=${m#*:}; dst=${rest%%:*}
  if [ -d "$src" ] && [ -n "$(ls -A "$dst" 2>/dev/null)" ]; then
    # A host directory already there (a venv under /opt/hpo, its interpreter)
    # stays visible: a tmpfs takes its place, its entries and then the
    # mount's are bound back in, the mount's winning a name both hold.
    keep=$(mktemp -d)
    script+="mount --bind '$dst' '$keep'; mount -t tmpfs tmpfs '$dst';"
    script+=" for e in '$keep'/* '$src'/*; do [ -e \"\$e\" ] || continue; t='$dst'/\${e##*/};"
    script+=" if [ -d \"\$e\" ]; then mkdir -p \"\$t\"; else touch \"\$t\"; fi; mount --bind \"\$e\" \"\$t\"; done;"
  else
    mkdir -p "$dst"; script+="mount --bind '$src' '$dst';"
  fi
done
script+=" exec env -i PATH=/usr/bin:/bin HOME=\"\$HOME\" ${envs[*]} \"\$NIGHTLY_HA_LOCAL_PY\" \"\$@\""
exec unshare -m --propagation private bash -c "$script" _ "$@"
SHIM
chmod +x "$shim/docker"
cd "$repo"
NIGHTLY_HA_LOCAL_PY=$py PATH="$shim:$PATH" python3 tests/nightly_ha.py --image "local-$version" "$@"
