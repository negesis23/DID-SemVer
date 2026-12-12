from __future__ import annotations

import os
import re
import select
import sys
from typing import TYPE_CHECKING

from didsemver.domain.compiler import compile_and_bump

if TYPE_CHECKING:
    from didsemver.entrypoints.tui.canvas_tui.did_sem_ver_canvas_tui import DidSemVerCanvasTUI


class DidSemVerCanvasTUIRunMixin:
    """Behaviour mixin: `DidSemVerCanvasTUI.run`."""

    def run(self: DidSemVerCanvasTUI) -> None:  # type: ignore[misc]
        if not sys.stdin.isatty():
            frame, _ = self.render_frame(120, 34)
            sys.stdout.write(frame + "\x1b[0m\n")
            sys.stdout.flush()
            return
        import termios
        import tty
        fd, old_term = sys.stdin.fileno(), termios.tcgetattr(sys.stdin.fileno())
        sgr_re = re.compile(r"\x1b\[<(\d+);(\d+);(\d+)([Mm])")
        try:
            tty.setraw(fd)
            sys.stdout.write("\x1b[?1049h\x1b[?25l\x1b[?1000h\x1b[?1002h\x1b[?1006h")
            sys.stdout.flush()
            running = True
            while running:
                frame, hitboxes = self.render_frame()
                sys.stdout.write(frame)
                sys.stdout.flush()
                if not select.select([fd], [], [], 0.25)[0]:
                    continue
                raw = os.read(fd, 1024).decode("utf-8", errors="ignore")
                pos = 0
                for m in sgr_re.finditer(raw):
                    btn, mx, my, kind = int(m.group(1)), int(m.group(2)) - 1, int(m.group(3)) - 1, m.group(4)
                    pos = m.end()
                    if btn in (64, 65):
                        self.cam_y += -2 if btn == 64 else 2
                    elif btn & 32 and self._dragging:
                        dx, dy = self._drag_last_x - mx, self._drag_last_y - my
                        if dx or dy:
                            self.cam_x, self.cam_y, self._drag_moved = self.cam_x + dx, self.cam_y + dy, True
                        self._drag_last_x, self._drag_last_y = mx, my
                    elif kind == "M" and (btn & 3) == 0:
                        self._dragging = True
                        self._drag_last_x = mx
                        self._drag_last_y = my
                        self._drag_moved = False
                    elif kind == "m":
                        if self._dragging and not self._drag_moved:
                            running = self._handle_click(mx, my, hitboxes)
                        self._dragging = False
                rem = raw[pos:] if pos else raw
                if rem in ("q", "Q", "\x03"):
                    running = False
                elif rem in ("1", "2", "3", "4", "5"):
                    self.tab, self.cam_x, self.cam_y = self.TABS[int(rem) - 1][0], -2, -4
                elif rem in ("r", "R"):
                    self.cam_x, self.cam_y = -2, -4
                elif rem in ("c", "C"):
                    self.snap = compile_and_bump(self.project_root)
                elif rem in ("\x1b[A", "w", "k"):
                    self.cam_y -= 2
                elif rem in ("\x1b[B", "s", "j"):
                    self.cam_y += 2
                elif rem in ("\x1b[D", "a", "h"):
                    self.cam_x -= 4
                elif rem in ("\x1b[C", "d", "l"):
                    self.cam_x += 4
        finally:
            sys.stdout.write("\x1b[?1006l\x1b[?1002l\x1b[?1000l\x1b[?25h\x1b[?1049l\x1b[0m")
            sys.stdout.flush()
            termios.tcsetattr(fd, termios.TCSADRAIN, old_term)
