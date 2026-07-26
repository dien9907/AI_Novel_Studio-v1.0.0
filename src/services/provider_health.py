"""Deterministic provider health tracking."""

from __future__ import annotations

import time
from datetime import datetime, timezone

from models.capability import ProviderHealth


class ProviderHealthTracker:
    def __init__(self, failure_threshold: int = 3) -> None:
        self.failure_threshold = failure_threshold
        self._health: dict[str, ProviderHealth] = {}

    def get(self, provider_name: str) -> ProviderHealth:
        return self._health.setdefault(provider_name, ProviderHealth())

    def record_success(self, provider_name: str, latency: float) -> ProviderHealth:
        health = self.get(provider_name)
        count = health.error_count + health.timeout_count
        health.average_latency = ((health.average_latency * count) + latency) / (count + 1)
        health.availability = True
        health.last_successful_request = datetime.now(timezone.utc).isoformat()
        return health

    def record_error(self, provider_name: str, timeout: bool = False) -> ProviderHealth:
        health = self.get(provider_name)
        if timeout:
            health.timeout_count += 1
        else:
            health.error_count += 1
        health.availability = (health.error_count + health.timeout_count) < self.failure_threshold
        return health

    def measure(self, provider_name: str, operation):
        started = time.perf_counter()
        try:
            result = operation()
        except TimeoutError:
            self.record_error(provider_name, timeout=True)
            raise
        except Exception:
            self.record_error(provider_name)
            raise
        self.record_success(provider_name, time.perf_counter() - started)
        return result
