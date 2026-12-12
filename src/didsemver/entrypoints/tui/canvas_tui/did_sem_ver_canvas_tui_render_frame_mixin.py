from __future__ import annotations

import shutil
from typing import TYPE_CHECKING

from didsemver.entrypoints.tui.framebuffer import (
    BG_HEADER,
    BG_PANEL,
    C_BLUE,
    C_CYAN,
    C_EMERALD,
    C_ROSE,
    C_VIOLET,
    FG_BRIGHT,
    FG_MUTED,
    FG_TEXT,
    Canvas2D,
    HitBox,
)
from didsemver.entrypoints.tui.views import (
    render_agents,
    render_blast,
    render_dag,
    render_loop,
    render_semver,
)

if TYPE_CHECKING:
    from didsemver.entrypoints.tui.canvas_tui.did_sem_ver_canvas_tui import DidSemVerCanvasTUI


class DidSemVerCanvasTUIRenderFrameMixin:
    """Behaviour mixin: `DidSemVerCanvasTUI.render_frame`."""

    def render_frame(  # type: ignore[misc]
        self: DidSemVerCanvasTUI, width: int | None = None, height: int | None = None,
    ) -> tuple[str, list[HitBox]]:
        if width is None or height is None:
            sz = shutil.get_terminal_size((120, 36))
            width, height = sz.columns, sz.lines
        c = Canvas2D(width, height, self.cam_x, self.cam_y)
        c.draw_grid()
        {
            "dag": render_dag, "loop": render_loop, "semver": render_semver, "blast": render_blast,
            "agents": render_agents,
        }[self.tab](c, self.snap, self.selected_id)

        c.fill_rect_screen(0, 0, width, 3, BG_HEADER)
        c.text_screen(2, 0, "◆ DID-SemVer v0.1.0 24-BIT CANVAS", C_CYAN, BG_HEADER, True)
        ver_str = f"v{self.snap.version.short_format()} | {self.snap.version.format()}"
        c.text_screen(
            max(30, width - len(ver_str) - 2), 0, ver_str[: max(10, width - 32)], C_VIOLET, BG_HEADER, True,
        )

        tx = 2
        for tid, label, col in self.TABS:
            act = self.tab == tid
            btn = f" {label} "
            c.text_screen(tx, 1, btn, FG_BRIGHT if act else col, (36, 52, 82) if act else BG_PANEL, act)
            c.hitboxes.append(HitBox(tid, "tab", tx, 1, len(btn), 1, label, {}))
            tx += len(btn) + 1

        ax = width - 2
        for aid, albl, acol in reversed([
            ("compile", " [C] COMPILE ", C_EMERALD),
            ("reset", " [R] CENTER ", C_BLUE),
            ("quit", " [Q] QUIT ", C_ROSE),
        ]):
            ax -= len(albl)
            if ax > tx + 2:
                c.text_screen(ax, 1, albl, acol, BG_PANEL, True)
                c.hitboxes.append(HitBox(aid, "action", ax, 1, len(albl), 1, aid, {}))
                ax -= 1

        by = height - 6
        c.fill_rect_screen(0, by, width, 6, BG_PANEL)
        sel_hb = next((h for h in c.hitboxes if h.id == self.selected_id), None)
        if sel_hb:
            c.text_screen(2, by + 1, f"INSPECTOR ▶ {sel_hb.title}", C_CYAN, BG_PANEL, True)
            c.text_screen(2, by + 2, sel_hb.payload.get("detail", "")[: width - 4], FG_TEXT, BG_PANEL)
            c.text_screen(2, by + 3, sel_hb.payload.get("constraint", "")[: width - 4], FG_MUTED, BG_PANEL)
        else:
            c.text_screen(
                2,
                by + 1,
                f"SNAPSHOT ▶ Profile: {self.snap.profile} | Rules: {len(self.snap.rules)} | "
                f"Manifest: {self.snap.manifest_state} | Violations: "
                f"{len(self.snap.violations)}",
                C_EMERALD if self.snap.gatekeeper_passed else C_ROSE,
                BG_PANEL,
                True,
            )
            c.text_screen(
                2, by + 2, f"Gatekeeper: {self.snap.gatekeeper_reason}"[: width - 4], FG_TEXT, BG_PANEL,
            )
            c.text_screen(
                2, by + 3, f"Cam: ({self.cam_x}, {self.cam_y}) · {self.status_msg}"[: width - 4], FG_MUTED,
                BG_PANEL,
            )
        c.text_screen(
            2, height - 1,
            "TOUCH/DRAG: Pan   CLICK: Inspect/Tab   [1-5]: Views   [C]: Compile   [R]: Reset   [Q]: Quit",
            FG_MUTED, BG_PANEL,
        )
        return c.to_ansi(), c.hitboxes
