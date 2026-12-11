from __future__ import annotations

from didsemver.entrypoints.tui.framebuffer.ansi_palette import BG_DEEP, FG_TEXT, RGB
from didsemver.entrypoints.tui.framebuffer.canvas2_d_box_mixin import Canvas2DBoxMixin
from didsemver.entrypoints.tui.framebuffer.canvas2_d_draw_grid_mixin import Canvas2DDrawGridMixin
from didsemver.entrypoints.tui.framebuffer.canvas2_d_fill_rect_mixin import Canvas2DFillRectMixin
from didsemver.entrypoints.tui.framebuffer.canvas2_d_fill_rect_screen_mixin import Canvas2DFillRectScreenMixin
from didsemver.entrypoints.tui.framebuffer.canvas2_d_put_mixin import Canvas2DPutMixin
from didsemver.entrypoints.tui.framebuffer.canvas2_d_put_screen_mixin import Canvas2DPutScreenMixin
from didsemver.entrypoints.tui.framebuffer.canvas2_d_text_mixin import Canvas2DTextMixin
from didsemver.entrypoints.tui.framebuffer.canvas2_d_text_screen_mixin import Canvas2DTextScreenMixin
from didsemver.entrypoints.tui.framebuffer.canvas2_d_to_ansi_mixin import Canvas2DToAnsiMixin
from didsemver.entrypoints.tui.framebuffer.canvas2_d_wire_h_elbow_mixin import Canvas2DWireHElbowMixin
from didsemver.entrypoints.tui.framebuffer.hit_box import HitBox


class Canvas2D(
    Canvas2DDrawGridMixin,
    Canvas2DPutMixin,
    Canvas2DPutScreenMixin,
    Canvas2DTextMixin,
    Canvas2DTextScreenMixin,
    Canvas2DFillRectMixin,
    Canvas2DFillRectScreenMixin,
    Canvas2DBoxMixin,
    Canvas2DWireHElbowMixin,
    Canvas2DToAnsiMixin,
):
    def __init__(self, view_w: int, view_h: int, cam_x: int, cam_y: int) -> None:
        self.view_w = view_w
        self.view_h = view_h
        self.cam_x = cam_x
        self.cam_y = cam_y
        self.cells: list[list[tuple[str, RGB, RGB, bool]]] = [
            [(" ", FG_TEXT, BG_DEEP, False) for _ in range(view_w)] for _ in range(view_h)
        ]
        self.hitboxes: list[HitBox] = []
