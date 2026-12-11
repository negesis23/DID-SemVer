from __future__ import annotations

from didsemver.entrypoints.tui.framebuffer.ansi_palette import BG_DEEP, FG_TEXT, RGB


class Canvas2DTextMixin:
    """Behaviour mixin: `Canvas2D.text`."""

    def text(
        self,
        wx: int,
        wy: int,
        s: str,
        fg: RGB = FG_TEXT,
        bg: RGB = BG_DEEP,
        bold: bool = False,
    ) -> None:
        for i, ch in enumerate(s):
            self.put(wx + i, wy, ch, fg, bg, bold)
