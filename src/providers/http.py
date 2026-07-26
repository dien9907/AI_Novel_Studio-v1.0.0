"""Small standard-library JSON HTTP helper for provider adapters."""

from __future__ import annotations

import json
import urllib.error
import urllib.request

from providers.base import ProviderError


def post_json(url: str, payload: dict, headers: dict[str, str] | None = None, timeout: float = 60.0) -> dict:
    request = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json", **(headers or {})}, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            value = json.loads(response.read().decode("utf-8"))
    except (OSError, json.JSONDecodeError, urllib.error.URLError) as error:
        raise ProviderError(f"Provider request failed: {url}") from error
    if not isinstance(value, dict):
        raise ProviderError("Provider response must be a JSON object")
    return value
