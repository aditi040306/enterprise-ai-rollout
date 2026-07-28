from dataclasses import dataclass, asdict
from threading import Lock
import random


@dataclass
class RolloutConfig:
    active_model: str = "v1"
    shadow_enabled: bool = True

    canary_enabled: bool = False
    canary_model: str = "v2"
    canary_percent: int = 0

    ab_test_enabled: bool = False
    ab_test_model: str = "v2"
    ab_test_percent: int = 50


class RolloutManager:
    def __init__(self):
        self._config = RolloutConfig()
        self._lock = Lock()

    def get_config(self):
        with self._lock:
            return asdict(self._config)

    def update_config(self, updates):
        with self._lock:
            for key, value in updates.items():
                if value is not None and hasattr(self._config, key):
                    setattr(self._config, key, value)

            self._config.canary_percent = max(0, min(100, self._config.canary_percent))
            self._config.ab_test_percent = max(0, min(100, self._config.ab_test_percent))

            return asdict(self._config)

    def choose_model_for_request(self):
        with self._lock:
            if self._config.ab_test_enabled:
                if random.randint(1, 100) <= self._config.ab_test_percent:
                    return self._config.ab_test_model, "ab_test", "B"

                return self._config.active_model, "ab_test", "A"

            if (
                self._config.canary_enabled
                and self._config.canary_percent > 0
                and random.randint(1, 100) <= self._config.canary_percent
            ):
                return self._config.canary_model, "canary", None

            return self._config.active_model, "active", None

    def get_shadow_model(self, decision_model):
        with self._lock:
            if not self._config.shadow_enabled:
                return None

            shadow_model = self._config.canary_model

            if shadow_model == decision_model:
                return None

            return shadow_model


rollout_manager = RolloutManager()