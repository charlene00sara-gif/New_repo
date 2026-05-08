#!/usr/bin/env python3
"""
俄罗斯方块 — 使用 tkinter（标准库，无需 pip 安装）。
若已安装 pygame，也可自行改写渲染层；当前版本零第三方依赖，便于在任意 Python 环境运行。
"""

from __future__ import annotations

import random
import tkinter as tk
from tkinter import font as tkfont
from typing import List, Optional, Sequence, Tuple

# --- 常量 ---
COLS = 10
VISIBLE_ROWS = 20
HIDDEN_ROWS = 2
ROWS = VISIBLE_ROWS + HIDDEN_ROWS
CELL = 32
SIDEBAR = 200
MARGIN = 16

BG = "#12121c"
GRID_LINE = "#28283a"
TEXT = "#e6e6f0"
ACCENT = "#78c8ff"

PIECE_COLORS = {
    "I": "#00c8dc",
    "O": "#f0dc00",
    "T": "#b400dc",
    "S": "#00dc50",
    "Z": "#dc3232",
    "J": "#2850dc",
    "L": "#f08c28",
}

SHAPES: dict[str, List[List[List[int]]]] = {
    "I": [
        [[0, 0, 0, 0], [1, 1, 1, 1], [0, 0, 0, 0], [0, 0, 0, 0]],
        [[0, 0, 1, 0], [0, 0, 1, 0], [0, 0, 1, 0], [0, 0, 1, 0]],
        [[0, 0, 0, 0], [0, 0, 0, 0], [1, 1, 1, 1], [0, 0, 0, 0]],
        [[0, 1, 0, 0], [0, 1, 0, 0], [0, 1, 0, 0], [0, 1, 0, 0]],
    ],
    "O": [
        [[0, 1, 1, 0], [0, 1, 1, 0], [0, 0, 0, 0], [0, 0, 0, 0]],
    ]
    * 4,
    "T": [
        [[0, 1, 0, 0], [1, 1, 1, 0], [0, 0, 0, 0], [0, 0, 0, 0]],
        [[0, 1, 0, 0], [0, 1, 1, 0], [0, 1, 0, 0], [0, 0, 0, 0]],
        [[0, 0, 0, 0], [1, 1, 1, 0], [0, 1, 0, 0], [0, 0, 0, 0]],
        [[0, 1, 0, 0], [1, 1, 0, 0], [0, 1, 0, 0], [0, 0, 0, 0]],
    ],
    "S": [
        [[0, 1, 1, 0], [1, 1, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]],
        [[0, 1, 0, 0], [0, 1, 1, 0], [0, 0, 1, 0], [0, 0, 0, 0]],
        [[0, 0, 0, 0], [0, 1, 1, 0], [1, 1, 0, 0], [0, 0, 0, 0]],
        [[1, 0, 0, 0], [1, 1, 0, 0], [0, 1, 0, 0], [0, 0, 0, 0]],
    ],
    "Z": [
        [[1, 1, 0, 0], [0, 1, 1, 0], [0, 0, 0, 0], [0, 0, 0, 0]],
        [[0, 0, 1, 0], [0, 1, 1, 0], [0, 1, 0, 0], [0, 0, 0, 0]],
        [[0, 0, 0, 0], [1, 1, 0, 0], [0, 1, 1, 0], [0, 0, 0, 0]],
        [[0, 1, 0, 0], [1, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 0]],
    ],
    "J": [
        [[1, 0, 0, 0], [1, 1, 1, 0], [0, 0, 0, 0], [0, 0, 0, 0]],
        [[0, 1, 1, 0], [0, 1, 0, 0], [0, 1, 0, 0], [0, 0, 0, 0]],
        [[0, 0, 0, 0], [1, 1, 1, 0], [0, 0, 1, 0], [0, 0, 0, 0]],
        [[0, 1, 0, 0], [0, 1, 0, 0], [1, 1, 0, 0], [0, 0, 0, 0]],
    ],
    "L": [
        [[0, 0, 1, 0], [1, 1, 1, 0], [0, 0, 0, 0], [0, 0, 0, 0]],
        [[0, 1, 0, 0], [0, 1, 0, 0], [0, 1, 1, 0], [0, 0, 0, 0]],
        [[0, 0, 0, 0], [1, 1, 1, 0], [1, 0, 0, 0], [0, 0, 0, 0]],
        [[1, 1, 0, 0], [0, 1, 0, 0], [0, 1, 0, 0], [0, 0, 0, 0]],
    ],
}

PIECE_NAMES = list(SHAPES.keys())


def cells_from_shape(
    name: str, rotation: int, px: int, py: int
) -> List[Tuple[int, int]]:
    g = SHAPES[name][rotation % 4]
    out: List[Tuple[int, int]] = []
    for r in range(4):
        for c in range(4):
            if g[r][c]:
                out.append((py + r, px + c))
    return out


def empty_board() -> List[List[Optional[str]]]:
    return [[None for _ in range(COLS)] for _ in range(ROWS)]


def valid_position(
    board: List[List[Optional[str]]],
    cells: Sequence[Tuple[int, int]],
) -> bool:
    for row, col in cells:
        if col < 0 or col >= COLS or row >= ROWS:
            return False
        if row >= 0 and board[row][col] is not None:
            return False
    return True


def lock_piece(
    board: List[List[Optional[str]]],
    name: str,
    cells: Sequence[Tuple[int, int]],
) -> None:
    for row, col in cells:
        if row >= 0:
            board[row][col] = name


def clear_lines(board: List[List[Optional[str]]]) -> int:
    kept: List[List[Optional[str]]] = []
    cleared = 0
    for row in range(ROWS):
        if all(board[row][c] is not None for c in range(COLS)):
            cleared += 1
        else:
            kept.append(board[row])
    while len(kept) < ROWS:
        kept.insert(0, [None for _ in range(COLS)])
    for i in range(ROWS):
        board[i] = kept[i]
    return cleared


def try_rotate(
    board: List[List[Optional[str]]],
    name: str,
    rotation: int,
    px: int,
    py: int,
    direction: int,
) -> Optional[Tuple[int, int, int]]:
    new_rot = (rotation + direction) % 4
    base = cells_from_shape(name, new_rot, px, py)
    if valid_position(board, base):
        return new_rot, px, py
    for dx in (-1, 1, -2, 2):
        cells = cells_from_shape(name, new_rot, px + dx, py)
        if valid_position(board, cells):
            return new_rot, px + dx, py
    for dy in (-1, 1):
        cells = cells_from_shape(name, new_rot, px, py + dy)
        if valid_position(board, cells):
            return new_rot, px, py + dy
    return None


def new_piece_name() -> str:
    return random.choice(PIECE_NAMES)


def spawn_piece(board: List[List[Optional[str]]]) -> Optional[dict]:
    name = new_piece_name()
    rotation = 0
    px = COLS // 2 - 2
    py = 0
    cells = cells_from_shape(name, rotation, px, py)
    if not valid_position(board, cells):
        return None
    return {"name": name, "rotation": rotation, "x": px, "y": py}


class TetrisApp:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("俄罗斯方块 Tetris")
        self.board_w = COLS * CELL + MARGIN * 2
        self.board_h = VISIBLE_ROWS * CELL + MARGIN * 2
        self.total_w = self.board_w + SIDEBAR
        self.total_h = self.board_h

        self.canvas = tk.Canvas(
            self.root,
            width=self.total_w,
            height=self.total_h,
            bg=BG,
            highlightthickness=0,
        )
        self.canvas.pack()

        self.font = tkfont.Font(family="Helvetica", size=12)
        self.font_title = tkfont.Font(family="Helvetica", size=14, weight="bold")

        self.board = empty_board()
        self.piece: Optional[dict] = spawn_piece(self.board)
        self.score = 0
        self.lines_total = 0
        self.level = 1
        self.game_over = False
        self.soft_drop = False

        self.fall_delay_ms = 800
        self._schedule_fall()

        self.root.bind("<Left>", lambda e: self._move(-1, 0))
        self.root.bind("<Right>", lambda e: self._move(1, 0))
        self.root.bind("<Down>", self._on_down_press)
        self.root.bind("<KeyRelease-Down>", self._on_down_release)
        self.root.bind("<Up>", lambda e: self._rotate())
        self.root.bind("<space>", lambda e: self._hard_drop())
        self.root.bind("<r>", lambda e: self._restart())
        self.root.bind("<R>", lambda e: self._restart())
        self.root.focus_set()

    def _fall_interval(self) -> int:
        base = max(120, self.fall_delay_ms - (self.level - 1) * 55)
        return max(40, base // 5) if self.soft_drop else base

    def _schedule_fall(self) -> None:
        self.root.after(self._fall_interval(), self._tick_gravity)

    def _tick_gravity(self) -> None:
        if not self.game_over and self.piece:
            cells = cells_from_shape(
                self.piece["name"],
                self.piece["rotation"],
                self.piece["x"],
                self.piece["y"] + 1,
            )
            if valid_position(self.board, cells):
                self.piece["y"] += 1
            else:
                self._lock_and_spawn()
        self._draw()
        self._schedule_fall()

    def _move(self, dx: int, dy: int) -> None:
        if self.game_over or not self.piece:
            return
        cells = cells_from_shape(
            self.piece["name"],
            self.piece["rotation"],
            self.piece["x"] + dx,
            self.piece["y"] + dy,
        )
        if valid_position(self.board, cells):
            self.piece["x"] += dx
            self.piece["y"] += dy
        self._draw()

    def _on_down_press(self, _event: tk.Event) -> None:  # type: ignore[name-defined]
        self.soft_drop = True
        self._draw()

    def _on_down_release(self, _event: tk.Event) -> None:  # type: ignore[name-defined]
        self.soft_drop = False
        self._draw()

    def _rotate(self) -> None:
        if self.game_over or not self.piece:
            return
        res = try_rotate(
            self.board,
            self.piece["name"],
            self.piece["rotation"],
            self.piece["x"],
            self.piece["y"],
            1,
        )
        if res:
            self.piece["rotation"], self.piece["x"], self.piece["y"] = res
        self._draw()

    def _hard_drop(self) -> None:
        if self.game_over or not self.piece:
            return
        while True:
            cells = cells_from_shape(
                self.piece["name"],
                self.piece["rotation"],
                self.piece["x"],
                self.piece["y"] + 1,
            )
            if valid_position(self.board, cells):
                self.piece["y"] += 1
                self.score += 2
            else:
                break
        self._lock_and_spawn()
        self._draw()

    def _lock_and_spawn(self) -> None:
        if not self.piece:
            return
        lock_piece(
            self.board,
            self.piece["name"],
            cells_from_shape(
                self.piece["name"],
                self.piece["rotation"],
                self.piece["x"],
                self.piece["y"],
            ),
        )
        cleared = clear_lines(self.board)
        if cleared:
            self.lines_total += cleared
            pts = {1: 100, 2: 300, 3: 500, 4: 800}.get(cleared, 800)
            self.score += pts * self.level
            self.level = self.lines_total // 10 + 1
        self.piece = spawn_piece(self.board)
        if self.piece is None:
            self.game_over = True

    def _restart(self) -> None:
        self.board = empty_board()
        self.piece = spawn_piece(self.board)
        self.score = 0
        self.lines_total = 0
        self.level = 1
        self.game_over = False
        self._draw()

    def _cell_rect(self, col: int, vis_row: int) -> Tuple[int, int, int, int]:
        x0 = MARGIN + col * CELL
        y0 = MARGIN + vis_row * CELL
        return x0 + 1, y0 + 1, x0 + CELL - 1, y0 + CELL - 1

    def _draw_block(self, col: int, vis_row: int, fill: str, outline: str) -> None:
        x0, y0, x1, y1 = self._cell_rect(col, vis_row)
        self.canvas.create_rectangle(x0, y0, x1, y1, fill=fill, outline=outline, width=1)

    def _ghost_y(self) -> Optional[Tuple[str, int, int, int]]:
        if not self.piece or self.game_over:
            return None
        gy = self.piece["y"]
        while True:
            nxt = cells_from_shape(
                self.piece["name"],
                self.piece["rotation"],
                self.piece["x"],
                gy + 1,
            )
            if valid_position(self.board, nxt):
                gy += 1
            else:
                break
        return self.piece["name"], self.piece["rotation"], self.piece["x"], gy

    def _draw(self) -> None:
        self.canvas.delete("all")

        for c in range(COLS + 1):
            x = MARGIN + c * CELL
            self.canvas.create_line(x, MARGIN, x, MARGIN + VISIBLE_ROWS * CELL, fill=GRID_LINE)
        for r in range(VISIBLE_ROWS + 1):
            y = MARGIN + r * CELL
            self.canvas.create_line(MARGIN, y, MARGIN + COLS * CELL, y, fill=GRID_LINE)

        for row in range(HIDDEN_ROWS, ROWS):
            vis = row - HIDDEN_ROWS
            for col in range(COLS):
                name = self.board[row][col]
                if name:
                    self._draw_block(col, vis, PIECE_COLORS[name], "#303050")

        g = self._ghost_y()
        if g:
            name, rot, gx, gy = g
            for row, col in cells_from_shape(name, rot, gx, gy):
                if row >= HIDDEN_ROWS:
                    self._draw_block(
                        col,
                        row - HIDDEN_ROWS,
                        "#2a2a38",
                        PIECE_COLORS[name],
                    )

        if self.piece and not self.game_over:
            name = self.piece["name"]
            for row, col in cells_from_shape(
                name,
                self.piece["rotation"],
                self.piece["x"],
                self.piece["y"],
            ):
                if row >= HIDDEN_ROWS:
                    self._draw_block(col, row - HIDDEN_ROWS, PIECE_COLORS[name], "#606080")

        sx = MARGIN + COLS * CELL + 12
        y = MARGIN
        for label, val in [("分数", str(self.score)), ("等级", str(self.level)), ("消行", str(self.lines_total))]:
            self.canvas.create_text(sx, y, anchor="nw", text=f"{label}: {val}", fill=TEXT, font=self.font)
            y += 28

        y += 12
        self.canvas.create_text(sx, y, anchor="nw", text="操作说明", fill=ACCENT, font=self.font_title)
        y += 26
        for line in ["← → 移动", "↑ 旋转", "↓ 软降", "空格 硬降", "R 重开"]:
            self.canvas.create_text(sx, y, anchor="nw", text=line, fill=TEXT, font=self.font)
            y += 22

        if self.game_over:
            self.canvas.create_rectangle(
                MARGIN,
                MARGIN,
                MARGIN + COLS * CELL,
                MARGIN + VISIBLE_ROWS * CELL,
                fill="#000000",
                stipple="gray50",
                outline="",
            )
            cx = MARGIN + COLS * CELL // 2
            cy = MARGIN + VISIBLE_ROWS * CELL // 2
            self.canvas.create_text(cx, cy, text="游戏结束", fill="#ff5050", font=self.font_title)
            self.canvas.create_text(cx, cy + 28, text="按 R 重新开始", fill=TEXT, font=self.font)

    def run(self) -> None:
        self._draw()
        self.root.mainloop()


def main() -> None:
    TetrisApp().run()


if __name__ == "__main__":
    main()
