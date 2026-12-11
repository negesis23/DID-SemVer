from __future__ import annotations

from didsemver.entrypoints.tui.framebuffer import (
    BG_CARD,
    BG_CARD_SEL,
    FG_BRIGHT,
    FG_MUTED,
    FG_TEXT,
    RGB,
    Canvas2D,
    HitBox,
)


def _node(
    c: Canvas2D,
    sel: str | None,
    nid: str,
    wx: int,
    wy: int,
    w: int,
    h: int,
    title: str,
    sub: str,
    badge: str,
    col: RGB,
    payload: dict[str, str],
    led: RGB,
) -> None:
    is_sel = sel == nid
    bg = BG_CARD_SEL if is_sel else BG_CARD
    c.box(wx, wy, w, h, FG_BRIGHT if is_sel else col, bg, title=title, double=is_sel)
    c.put(wx + 2, wy + 1, "●", led, bg, True)
    c.text(wx + 4, wy + 1, badge[: w - 6], col, bg, True)
    c.text(wx + 2, wy + 2, sub[: w - 4], FG_TEXT, bg)
    if h >= 5:
        c.text(wx + 2, wy + 3, payload.get("footer", "")[: w - 4], FG_MUTED, bg)
    c.hitboxes.append(HitBox(nid, "node", wx - c.cam_x, wy - c.cam_y, w, h, title, payload))
