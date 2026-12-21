# `nightly_ha_local.sh`

- `nightly_ha_local.sh` — `<HA version> [nightly_ha.py arguments]`; runs
  `tests/nightly_ha.py` where no Docker daemon can pull the Home Assistant
  image: a `docker` shim replays `docker_command`'s argv (the `/config` and
  `/opt/hpo` bind mounts, `--add-host`, `-e`) in a private mount namespace,
  on a venv holding `homeassistant==<version>` under the wheel's own
  `package_constraints.txt`. When: reproducing a `nightly-ha` arm (the floor
  is `hacs.json`'s `homeassistant`) from a cloud seat. Refusal: not root.
  Limit: not the image's interpreter, and no `--cap-add`, so
  `hb:positive_control`'s sampler arm fails at every head here; read the
  checks under test, not the exit status.
