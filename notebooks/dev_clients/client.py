"""Small JSON-over-HTTP client shared by the dev notebooks."""

from __future__ import annotations

from typing import Any
from urllib.parse import urljoin

import requests


class ServiceError(RuntimeError):
    """Raised when a service request fails or returns invalid JSON."""


class JSONClient:
    def __init__(self, base_url: str, *, timeout: float = 8.0):
        self.base_url = base_url.rstrip("/") + "/"
        self.timeout = timeout
        self.session = requests.Session()

    def get(self, path: str = "/", *, params: dict | None = None) -> Any:
        """GET a service endpoint and return its decoded JSON response."""
        url = urljoin(self.base_url, path.lstrip("/"))
        try:
            response = self.session.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise ServiceError(f"GET {url} failed: {exc}") from exc

        try:
            return response.json()
        except ValueError as exc:
            raise ServiceError(
                f"GET {url} returned non-JSON content "
                f"(HTTP {response.status_code})"
            ) from exc

    def close(self) -> None:
        self.session.close()
