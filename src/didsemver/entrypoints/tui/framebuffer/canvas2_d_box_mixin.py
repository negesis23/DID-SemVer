from __future__ import annotations

from typing import TYPE_CHECKING

from didsemver.entrypoints.tui.framebuffer.ansi_palette import FG_MUTED, RGB

if TYPE_CHECKING:
    from didsemver.entrypoints.tui.framebuffer.canvas2_d import Canvas2D


class Canvas2DBoxMixin:
    """Behaviour mixin: `Canvas2D.box`."""

    def box(  # type: ignore[misc]
        self: Canvas2D,
        wx: int,
        wy: int,
        w: int,
        h: int,
        border_fg: RGB,
        bg: RGB,
        title: str = "",
        double: bool = False,
    ) -> None:
        for dy in range(1, h + 1):
            self.put(wx + w, wy + dy, " ", FG_MUTED, (7, 9, 16), False)
        for dx in range(1, w + 1):
            self.put(wx + dx, wy + h, " ", FG_MUTED, (7, 9, 16), False)
        self.fill_rect(wx, wy, w, h, bg)
        tl, tr, bl, br, hz, vt = ("┏", "┓", "┗", "┛", "━", "┃") if double else ("╭", "╮", "╰", "╯", "─", "│")
        self.put(wx, wy, tl, border_fg, bg, True)
        self.put(wx + w - 1, wy, tr, border_fg, bg, True)
        self.put(wx, wy + h - 1, bl, border_fg, bg, True)
        self.put(wx + w - 1, wy + h - 1, br, border_fg, bg, True)
        for dx in range(1, w - 1):
            self.put(wx + dx, wy, hz, border_fg, bg, True)
            self.put(wx + dx, wy + h - 1, hz, border_fg, bg, True)
        for dy in range(1, h - 1):
            self.put(wx, wy + dy, vt, border_fg, bg, True)
            self.put(wx + w - 1, wy + dy, vt, border_fg, bg, True)
        if title:
            self.text(wx + 2, wy, f" {title[:max(1, w - 6)]} ", border_fg, bg, True)
