#!/bin/bash
# up.sh <old|new> <port> [keep]: a clean Home Assistant on its own port with the prototype in it; keep = start the same one again
cd ./ha; V=$1; P=$2; C=cfg-$V
if [ "$3" != keep ]; then
  rm -rf $C; mkdir -p $C/custom_components; cp -r ${SRC:-./base}/custom_components/heatpump_optimizer $C/custom_components/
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
fi
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
nohup nice -n 12 $V/bin/python -m homeassistant -c $PWD/$C --skip-pip >> $V.log 2>&1 < /dev/null &
echo $! > $V.pid
