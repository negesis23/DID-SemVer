from __future__ import annotations

import os


def _pid_alive(pid: int | None) -> bool:
    if not pid or pid <= 0:
        return True  # No PID provided -> rely on TTL
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return False
