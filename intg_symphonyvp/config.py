"""Validated Symphony VP connection configuration."""

from dataclasses import dataclass, field
from typing import Any

DEFAULT_PORT = 80


@dataclass
class SymphonyVPConfig:
    """Connection details and last-known schema persisted per device."""

    identifier: str
    name: str
    host: str
    port: int = DEFAULT_PORT
    schema_cache: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not isinstance(self.identifier, str) or not self.identifier.strip():
            raise ValueError("Device identifier must not be empty")
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Device name must not be empty")
        if not isinstance(self.host, str) or not self.host.strip():
            raise ValueError("Device host must not be empty")
        if (
            isinstance(self.port, bool)
            or not isinstance(self.port, int)
            or not 1 <= self.port <= 65535
        ):
            raise ValueError("Symphony VP port must be an integer between 1 and 65535")
        if not isinstance(self.schema_cache, dict):
            self.schema_cache = {}
