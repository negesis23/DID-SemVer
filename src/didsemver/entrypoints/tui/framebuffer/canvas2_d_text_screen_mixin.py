from __future__ import annotations

from didsemver.entrypoints.tui.framebuffer.ansi_palette import BG_HEADER, FG_TEXT, RGB


class Canvas2DTextScreenMixin:
    """Behaviour mixin: `Canvas2D.text_screen`."""

    def text_screen(
        self,
        sx: int,
        sy: int,
        s: str,
        fg: RGB = FG_TEXT,
        bg: RGB = BG_HEADER,
        bold: bool = False,
    ) -> None:
        for i, ch in enumerate(s):
            self.put_screen(sx + i, sy, ch, fg, bg, bold)
