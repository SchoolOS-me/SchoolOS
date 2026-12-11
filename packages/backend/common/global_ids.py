"""Compatibility helpers for existing opaque notification identifiers."""

import base64


def to_global_id(type_name: str, value: object) -> str:
    raw = f"{type_name}:{value}".encode("utf-8")
    return base64.b64encode(raw).decode("ascii")


def from_global_id(value: str) -> tuple[str, str]:
    decoded = base64.b64decode(value).decode("utf-8")
    type_name, separator, object_id = decoded.partition(":")
    if not separator:
        raise ValueError("Invalid opaque identifier")
    return type_name, object_id
