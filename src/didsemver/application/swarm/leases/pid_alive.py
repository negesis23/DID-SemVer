from __future__ import annotations

import os
from typing import Optional


def _pid_alive(pid: Optional[int]) -> bool:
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
