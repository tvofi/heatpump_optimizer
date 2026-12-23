import importlib
for m in ["homeassistant.core","homeassistant.config_entries","homeassistant.helpers.aiohttp_client","homeassistant.util.yaml","homeassistant.components.sensor","homeassistant.components.recorder","homeassistant.components.stt","homeassistant.components.tts","homeassistant.components.assist_pipeline","homeassistant.components.bluetooth","homeassistant.components.cloud","habluetooth","hass_nabucasa","snitun","audioop","acme","josepy","optype","grpc","boto3","regex","btsocket","bluetooth_auto_recovery","urllib3","uv"]:
    try: importlib.import_module(m); print("ok  ",m)
    except BaseException as e: print("FAIL",m,type(e).__name__,str(e)[:140])
