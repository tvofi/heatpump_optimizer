#!/bin/bash
# up.sh <old|new> <port> [keep]: a clean Home Assistant on its own port with the prototype in it; keep = start the same one again
cd LAB/ha; V=$1; P=$2; C=cfg-$V
if [ "$3" != keep ]; then
  rm -rf $C; mkdir -p $C/custom_components; cp -r ${SRC:-LAB/base}/custom_components/heatpump_optimizer $C/custom_components/
  cat > $C/configuration.yaml <<Y
homeassistant:
  name: Lab
  latitude: 59.3
  longitude: 18.1
  elevation: 20
  unit_system: metric
  time_zone: Europe/Stockholm
  currency: SEK
  country: SE
http:
  server_host: 127.0.0.1
  server_port: $P
frontend:
config:
history:
demo:
logger:
  default: warning
  logs:
    custom_components.heatpump_optimizer: info
Y
  # the newest version reverts web settings nobody confirmed after five minutes and restarts: hand it confirmed ones
  if [ $V = new ]; then mkdir -p $C/.storage; sed -i '/^http:/,/server_port/d' $C/configuration.yaml
    echo '{"version":3,"minor_version":2,"key":"http","data":{"stable":{"server_port":'$P',"server_host":["127.0.0.1"],"ssl_peer_certificate_remote":false,"cors_allowed_origins":["https://cast.home-assistant.io"],"login_attempts_threshold":-1,"ip_ban_enabled":true,"ssl_profile":"intermediate_v6","use_x_frame_options":true,"created_at":"2027-01-02T00:00:00+00:00","error":null,"error_message":null},"pending":null,"yaml_migration_done":true}}' > $C/.storage/http; fi
fi
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
nohup $V/bin/python -m homeassistant -c $PWD/$C --skip-pip >> $V.log 2>&1 < /dev/null &
echo $! > $V.pid
