from __future__ import annotations

from typing import TYPE_CHECKING

from didsemver.entrypoints.tui.framebuffer.ansi_palette import BG_DEEP, C_BLUE, RGB

if TYPE_CHECKING:
    from didsemver.entrypoints.tui.framebuffer.canvas2_d import Canvas2D


class Canvas2DWireHElbowMixin:
    """Behaviour mixin: `Canvas2D.wire_h_elbow`."""

    def wire_h_elbow(self: Canvas2D, x1: int, y1: int, x2: int, y2: int, fg: RGB = C_BLUE) -> None:  # type: ignore[misc]
        mid_x = (x1 + x2) // 2
        for x in range(x1, mid_x, 1 if mid_x >= x1 else -1):
            self.put(x, y1, "─", fg, BG_DEEP)
        if y1 != y2:
            self.put(mid_x, y1, "╮" if y2 > y1 else "╯", fg, BG_DEEP)
            for y in range(y1 + (1 if y2 > y1 else -1), y2, 1 if y2 > y1 else -1):
                self.put(mid_x, y, "│", fg, BG_DEEP)
            self.put(mid_x, y2, "╰" if y2 > y1 else "╭", fg, BG_DEEP)
        else:
            self.put(mid_x, y1, "─", fg, BG_DEEP)
        for x in range(mid_x + (1 if x2 >= mid_x else -1), x2, 1 if x2 >= mid_x else -1):
            self.put(x, y2, "─", fg, BG_DEEP)
        self.put(x2, y2, "▶" if x2 >= x1 else "◀", fg, BG_DEEP, True)
