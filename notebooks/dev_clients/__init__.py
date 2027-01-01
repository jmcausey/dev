"""Reusable clients for the local dev service network."""

from .client import JSONClient, ServiceError
from .services import astronomy, cl, meta, services, weather

__all__ = [
    "JSONClient",
    "ServiceError",
    "weather",
    "astronomy",
    "cl",
    "meta",
    "services",
]
