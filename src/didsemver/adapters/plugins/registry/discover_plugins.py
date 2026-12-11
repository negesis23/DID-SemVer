from __future__ import annotations

from importlib.metadata import entry_points
from typing import Any, Dict

from didsemver.adapters.plugins.registry.registry_constants import PLUGIN_GROUP


def discover_plugins() -> Dict[str, Any]:
    """Discover installed 3rd-party plugins registered under `didsemver.plugins`."""
    discovered: Dict[str, Any] = {}
    for ep in entry_points(group=PLUGIN_GROUP):
        try:
            obj = ep.load()
            discovered[ep.name] = obj
        except Exception as exc:
            discovered[ep.name] = {"error": str(exc)}
    return discovered
