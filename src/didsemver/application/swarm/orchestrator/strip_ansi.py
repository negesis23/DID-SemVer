from __future__ import annotations

from didsemver.application.swarm.orchestrator.orchestrator_constants import _ANSI_OSC_RE


def _strip_ansi(text: str) -> str:
    return _ANSI_OSC_RE.sub("", text or "")
