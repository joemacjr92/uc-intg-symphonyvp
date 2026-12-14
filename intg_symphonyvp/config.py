"""Validated Symphony VP connection configuration."""

from dataclasses import dataclass, field
import ipaddress
import re
from typing import Any
from urllib.parse import urlsplit

DEFAULT_PORT = 80


def normalize_host(host: str) -> str:
    """Normalize a setup host to a bare hostname or IP literal.

    The API port is configured separately. Only an optional http:// scheme
    and trailing slashes are accepted; paths, credentials, query strings,
    fragments, embedded ports, and other schemes are rejected.
    """
    if not isinstance(host, str):
        raise ValueError("Enter a valid IP address or hostname.")
    value = host.strip()
    if not value:
        raise ValueError("IP address or hostname is required.")

    if "?" in value or "#" in value:
        raise ValueError("Enter only an IP address or hostname, without a query or fragment.")

    # Accept bracketed or unbracketed IPv6 input, but store it unbracketed.
    ipv6_candidate = value[1:-1] if value.startswith("[") and value.endswith("]") else value
    try:
        return ipaddress.IPv6Address(ipv6_candidate).compressed
    except ipaddress.AddressValueError:
        pass

    if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*://", value):
        parsed = urlsplit(value)
        if parsed.scheme.lower() != "http":
            raise ValueError("Only the http:// scheme is supported; enter the Symphony VP HTTP address.")
        if parsed.username is not None or parsed.password is not None:
            raise ValueError("Do not include a username or password in the host address.")
        try:
            embedded_port = parsed.port
        except ValueError as err:
            raise ValueError("The host address contains an invalid port; enter the port in the separate HTTP Port field.") from err
        if embedded_port is not None:
            raise ValueError("Do not include a port in the host address; use the separate HTTP Port field.")
        if parsed.query or parsed.fragment or parsed.path.strip("/"):
            raise ValueError("Enter only an IP address or hostname, without a path, query, or fragment.")
        value = parsed.hostname or ""
    elif re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", value):
        raise ValueError("Unsupported URL scheme. Use a hostname, IP address, or optional http:// address.")

    value = value.rstrip("/")
    if not value or any(char.isspace() for char in value) or any(char in value for char in "/?#@"):
        raise ValueError("Enter a valid IP address or hostname without a path or URL components.")

    if value.startswith("[") or value.endswith("]"):
        if not (value.startswith("[") and value.endswith("]")):
            raise ValueError("Enter a valid IPv6 address.")
        try:
            return ipaddress.IPv6Address(value[1:-1]).compressed
        except ipaddress.AddressValueError as err:
            raise ValueError("Enter a valid IPv6 address.") from err

    if ":" in value:
        try:
            return ipaddress.IPv6Address(value).compressed
        except ipaddress.AddressValueError as err:
            raise ValueError("IPv6 addresses must be entered without a port.") from err

    try:
        return str(ipaddress.IPv4Address(value))
    except ipaddress.AddressValueError:
        pass

    # Do not accept malformed dotted-quad values as DNS hostnames.
    if re.fullmatch(r"[0-9.]+", value):
        raise ValueError("Enter a valid IPv4 address.")

    hostname = value[:-1] if value.endswith(".") else value
    if len(hostname) > 253 or not hostname:
        raise ValueError("Enter a valid hostname.")
    labels = hostname.split(".")
    if any(
        not label
        or len(label) > 63
        or not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?", label)
        for label in labels
    ):
        raise ValueError("Enter a valid hostname.")
    return value


def build_base_url(host: str, port: int) -> str:
    """Build the API base URL, adding brackets around IPv6 literals."""
    normalized = normalize_host(host)
    if isinstance(port, bool) or not isinstance(port, int) or not 1 <= port <= 65535:
        raise ValueError("Symphony VP port must be an integer between 1 and 65535")
    try:
        address = ipaddress.ip_address(normalized)
        url_host = f"[{normalized}]" if address.version == 6 else normalized
    except ValueError:
        url_host = normalized
    return f"http://{url_host}:{port}"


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
        self.host = normalize_host(self.host)
        if (
            isinstance(self.port, bool)
            or not isinstance(self.port, int)
            or not 1 <= self.port <= 65535
        ):
            raise ValueError("Symphony VP port must be an integer between 1 and 65535")
        if not isinstance(self.schema_cache, dict):
            self.schema_cache = {}
