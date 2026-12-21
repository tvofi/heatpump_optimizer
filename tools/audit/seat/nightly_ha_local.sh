#!/bin/bash
# usage: nightly_ha_local.sh <HA version> [tests/nightly_ha.py arguments]
#
# Runs tests/nightly_ha.py where no Docker daemon can pull the Home Assistant
# image (a cloud seat: Docker Hub answers 429, ghcr's blob host is refused by
# the proxy). A shim named `docker` takes the `docker run` argv nightly_ha.py
# builds (docker_command) and runs its python3 entrypoint in a private mount
# namespace instead: the same /config and /opt/hpo bind mounts, the
# --add-host entries in a bind-mounted /etc/hosts, the -e variables over an
# emptied environment (a container inherits none of the host's, and the
# host's SSL_CERT_FILE would hide the CA the driver appends to certifi).
# The interpreter is a venv holding homeassistant==<version> under the
# wheel's own package_constraints.txt, plus the manifest's requirements.
#
# What it is not: the image. The interpreter is the host's python3.13, not
# the image's, and --cap-add is dropped, so hb:positive_control's py-spy
# sampler arm fails here at every head (no ptrace grant); read the a*/plan
# checks, not the run's overall exit. Needs root (unshare -m, mount --bind).
#
# HPO_NIGHTLY_HA_VENV overrides the venv directory.
set -euo pipefail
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
  mkdir -p "$dst"; script+="mount --bind '$src' '$dst';"
done
script+=" exec env -i PATH=/usr/bin:/bin HOME=\"\$HOME\" ${envs[*]} \"\$NIGHTLY_HA_LOCAL_PY\" \"\$@\""
exec unshare -m --propagation private bash -c "$script" _ "$@"
SHIM
chmod +x "$shim/docker"
cd "$repo"
NIGHTLY_HA_LOCAL_PY=$py PATH="$shim:$PATH" python3 tests/nightly_ha.py --image "local-$version" "$@"
