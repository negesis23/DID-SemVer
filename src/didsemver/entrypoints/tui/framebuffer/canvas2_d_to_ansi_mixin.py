from __future__ import annotations

from typing import TYPE_CHECKING

from didsemver.entrypoints.tui.framebuffer.ansi_palette import RGB

if TYPE_CHECKING:
    from didsemver.entrypoints.tui.framebuffer.canvas2_d import Canvas2D


class Canvas2DToAnsiMixin:
    """Behaviour mixin: `Canvas2D.to_ansi`."""

    def to_ansi(self: Canvas2D) -> str:  # type: ignore[misc]
        out: list[str] = ["\x1b[H"]
        lfg: RGB | None = None
        lbg: RGB | None = None
        lbold: bool | None = None
        for sy in range(self.view_h):
            parts: list[str] = []
            for sx in range(self.view_w):
                ch, fg, bg, bold = self.cells[sy][sx]
                if bold != lbold:
                    parts.append("\x1b[1m" if bold else "\x1b[22m")
                    lbold = bold
                if fg != lfg:
                    parts.append(f"\x1b[38;2;{fg[0]};{fg[1]};{fg[2]}m")
                    lfg = fg
                if bg != lbg:
                    parts.append(f"\x1b[48;2;{bg[0]};{bg[1]};{bg[2]}m")
                    lbg = bg
                parts.append(ch)
            out.append("".join(parts))
            if sy < self.view_h - 1:
                out.append("\r\n")
        return "".join(out)
