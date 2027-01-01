"""Configured clients for services on the cl_shared_data Docker network."""

from __future__ import annotations

import os

from .client import JSONClient


class WeatherClient(JSONClient):
    def current(self, location: str | None = None):
        params = {"location": location} if location else None
        return self.get("/api/v1/weather", params=params)


class AstronomyClient(JSONClient):
    def latest(self):
        return self.get("/api/latest")


def _url(variable: str, default: str) -> str:
    return os.getenv(variable, default)


weather = WeatherClient(
    _url("WEATHER_SERVICE_URL", "http://weather-web-1:5002")
)
astronomy = AstronomyClient(
    _url("ASTRONOMY_SERVICE_URL", "http://astronomy-web-1:5003")
)
cl = JSONClient(_url("CL_SERVICE_URL", "http://cl-web-1:5001"))
meta = JSONClient(_url("META_SERVICE_URL", "http://meta-web-1:5004"))

# A named collection is handy for simple connection checks and iteration.
services = {
    "weather": weather,
    "astronomy": astronomy,
    "cl": cl,
    "meta": meta,
}
