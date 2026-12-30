INCOMPLETE (blocked: the suite cannot import in this box's provisioned environments)

Head: 960fe257160de808328b51f3c9435e398dc3452e (handoff-wip/r12-m2-final-complete). Base for GOLDEN_REF: e6494df9f1ae41f006d10eac922fbf4f9bd0d47b (merge-base with origin/main). GOLDEN_MODE=drift. Clean detached worktree at the head.

Result: 0 of 10 scripts ran past import. Every script exits rc=1 with no checks run. No check count, no pass or fail is claimed.

| script | rc | seconds | last line |
|---|---|---|---|
| tests/config_flow_steps.py | 1 | 1 | `ModuleNotFoundError: No module named 'scipy'` |
| tests/features.py | 1 | 3 | `ModuleNotFoundError: No module named 'paho'` |
| tests/features_actuation.py | 1 | 2 | `ModuleNotFoundError: No module named 'paho'` |
| tests/features_dhw.py | 1 | 2 | `ModuleNotFoundError: No module named 'paho'` |
| tests/features_inputs.py | 1 | 1 | `ModuleNotFoundError: No module named 'paho'` |
| tests/features_model.py | 1 | 3 | `ModuleNotFoundError: No module named 'paho'` |
| tests/features_plan.py | 1 | 3 | `ModuleNotFoundError: No module named 'paho'` |
| tests/features_surface.py | 1 | 3 | `ModuleNotFoundError: No module named 'paho'` |
| tests/guard_pins.py | 1 | 3 | `ModuleNotFoundError: No module named 'paho'` |
| tests/optimality.py | 1 | 0 | `ModuleNotFoundError: No module named 'scipy'` |

Cause: the suite imports `homeassistant` (tests/harness.py:38) and, through it, `paho` and `scipy`. The cloud toolchain provides them as follows: `/opt/hpo/venv-ci` (python 3.14.7, numpy 2.5.5) has no `homeassistant`; `/opt/hpo/venv-ha` (python 3.14.7, numpy 2.5.5) has `homeassistant` but no `paho`, and no `scipy`. `tools/audit/seat/cloud-setup.sh:18` records that venv-ha has no scipy and no paho by design. No requirement file in the tree declares `paho-mqtt`; `scipy==1.18.1` is pinned in `tests/requirements-ci.txt:767` for venv-ci only.
Not attempted: installing `paho-mqtt` or `scipy` into either venv. Neither package is declared for these environments, so installing it here would be improvising the environment rather than running the suite as declared. The owner or the toolchain must say which environment carries the suite.

Last five lines of each traceback (the full logs are on this box only):

tests/config_flow_steps.py:
      File "~/m2wt/tests/golden.py", line 50, in <module>
        from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
      File "~/m2wt/custom_components/heatpump_optimizer/optimizer.py", line 56, in <module>
        from scipy.optimize import minimize
    ModuleNotFoundError: No module named 'scipy'

tests/features.py:
      File "/opt/hpo/venv-ha/lib/python3.14/site-packages/homeassistant/components/mqtt/debug_info.py", line 15, in <module>
        from .models import DATA_MQTT, PublishPayloadType
      File "/opt/hpo/venv-ha/lib/python3.14/site-packages/homeassistant/components/mqtt/models.py", line 13, in <module>
        from paho.mqtt.client import MQTTMessage
    ModuleNotFoundError: No module named 'paho'

tests/features_actuation.py:
      File "/opt/hpo/venv-ha/lib/python3.14/site-packages/homeassistant/components/mqtt/debug_info.py", line 15, in <module>
        from .models import DATA_MQTT, PublishPayloadType
      File "/opt/hpo/venv-ha/lib/python3.14/site-packages/homeassistant/components/mqtt/models.py", line 13, in <module>
        from paho.mqtt.client import MQTTMessage
    ModuleNotFoundError: No module named 'paho'

tests/features_dhw.py:
      File "/opt/hpo/venv-ha/lib/python3.14/site-packages/homeassistant/components/mqtt/debug_info.py", line 15, in <module>
        from .models import DATA_MQTT, PublishPayloadType
      File "/opt/hpo/venv-ha/lib/python3.14/site-packages/homeassistant/components/mqtt/models.py", line 13, in <module>
        from paho.mqtt.client import MQTTMessage
    ModuleNotFoundError: No module named 'paho'

tests/features_inputs.py:
      File "/opt/hpo/venv-ha/lib/python3.14/site-packages/homeassistant/components/mqtt/debug_info.py", line 15, in <module>
        from .models import DATA_MQTT, PublishPayloadType
      File "/opt/hpo/venv-ha/lib/python3.14/site-packages/homeassistant/components/mqtt/models.py", line 13, in <module>
        from paho.mqtt.client import MQTTMessage
    ModuleNotFoundError: No module named 'paho'

tests/features_model.py:
      File "/opt/hpo/venv-ha/lib/python3.14/site-packages/homeassistant/components/mqtt/debug_info.py", line 15, in <module>
        from .models import DATA_MQTT, PublishPayloadType
      File "/opt/hpo/venv-ha/lib/python3.14/site-packages/homeassistant/components/mqtt/models.py", line 13, in <module>
        from paho.mqtt.client import MQTTMessage
    ModuleNotFoundError: No module named 'paho'

tests/features_plan.py:
      File "/opt/hpo/venv-ha/lib/python3.14/site-packages/homeassistant/components/mqtt/debug_info.py", line 15, in <module>
        from .models import DATA_MQTT, PublishPayloadType
      File "/opt/hpo/venv-ha/lib/python3.14/site-packages/homeassistant/components/mqtt/models.py", line 13, in <module>
        from paho.mqtt.client import MQTTMessage
    ModuleNotFoundError: No module named 'paho'

tests/features_surface.py:
      File "/opt/hpo/venv-ha/lib/python3.14/site-packages/homeassistant/components/mqtt/debug_info.py", line 15, in <module>
        from .models import DATA_MQTT, PublishPayloadType
      File "/opt/hpo/venv-ha/lib/python3.14/site-packages/homeassistant/components/mqtt/models.py", line 13, in <module>
        from paho.mqtt.client import MQTTMessage
    ModuleNotFoundError: No module named 'paho'

tests/guard_pins.py:
      File "/opt/hpo/venv-ha/lib/python3.14/site-packages/homeassistant/components/mqtt/debug_info.py", line 15, in <module>
        from .models import DATA_MQTT, PublishPayloadType
      File "/opt/hpo/venv-ha/lib/python3.14/site-packages/homeassistant/components/mqtt/models.py", line 13, in <module>
        from paho.mqtt.client import MQTTMessage
    ModuleNotFoundError: No module named 'paho'

tests/optimality.py:
        from heatpump_optimizer.optimizer import (
            HeatPumpOptimizer, OptimizationConfig)
      File "~/m2wt/custom_components/heatpump_optimizer/optimizer.py", line 56, in <module>
        from scipy.optimize import minimize
    ModuleNotFoundError: No module named 'scipy'

Not run: the FAIL-line listing (there are no FAIL lines: nothing ran), the solo re-run of red scripts, and the run at origin/main dfbf802919. All three need a working environment first. The same import error would occur at origin/main dfbf802919, which was not run.

Decision: this run cannot say whether the late-repairs merge may land at 960fe257160de808328b51f3c9435e398dc3452e. The decision is open until the suite runs.
