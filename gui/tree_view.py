"""Draw the latest AI search tree in a scrollable window."""

import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional

from core.node import Node, NodeType


class TreeView(tk.Toplevel):
    MAX_VISIBLE_NODES = 2000
    NODE_WIDTH = 82
    NODE_HEIGHT = 58
    X_GAP = 18
    Y_GAP = 100
    MARGIN = 24

    def __init__(self, parent, tree: Node, algorithm: str, on_close: Callable[[], None]):
        super().__init__(parent)
        self.tree = tree
        self.algorithm = algorithm
        self.on_close = on_close

        self.title(f"{algorithm} search tree")
        self.geometry("900x650")
        self.minsize(500, 350)
        self.transient(parent.winfo_toplevel())
        self.protocol("WM_DELETE_WINDOW", self.close)

        toolbar = ttk.Frame(self, padding=8)
        toolbar.pack(fill="x")
        ttk.Label(toolbar, text="Show through:").pack(side="left")
        self.depth = tk.StringVar(value="Depth 2")
        selector = ttk.Combobox(
            toolbar,
            textvariable=self.depth,
            values=("Depth 1", "Depth 2", "Depth 3", "Depth 4", "Depth 5", "Depth 6", "Full tree"),
            state="readonly",
            width=12,
        )
        selector.pack(side="left", padx=(6, 12))
        selector.bind("<<ComboboxSelected>>", self.draw_tree)
        ttk.Label(toolbar, text="▲ MAX   ▼ MIN   ○ CHANCE").pack(side="left", padx=(0, 12))
        self.summary = ttk.Label(toolbar)
        self.summary.pack(side="left")

        content = ttk.Frame(self, padding=(8, 0, 8, 8))
        content.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(content, background="#f4f7fb", highlightthickness=0)
        vertical = ttk.Scrollbar(content, orient="vertical", command=self.canvas.yview)
        horizontal = ttk.Scrollbar(content, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")
        content.rowconfigure(0, weight=1)
        content.columnconfigure(0, weight=1)

        self.draw_tree()

    def set_tree(self, tree: Node, algorithm: str) -> None:
        self.tree = tree
        self.algorithm = algorithm
        self.title(f"{algorithm} search tree")
        self.draw_tree()

    def _visible_tree(self, max_depth: Optional[int]):
        remaining = self.MAX_VISIBLE_NODES - 1
        shown = 1
        limited = False

        def build(node: Node, level: int, parent: Optional[Node]):
            nonlocal remaining, shown, limited
            item = {
                "node": node,
                "level": level,
                "parent": parent,
                "children": [],
                "best": False,
            }
            if max_depth is not None and level >= max_depth:
                return item

            best_child = None
            if node.type is not NodeType.CHANCE:
                best_child = next(
                    (child for child in node.children
                     if not child.pruned and child.value == node.value),
                    None,
                )
            for child in node.children:
                if remaining <= 0:
                    item["children"].append({"node": None, "level": level + 1, "children": []})
                    limited = True
                    break
                remaining -= 1
                shown += 1
                child_item = build(child, level + 1, node)
                child_item["best"] = child is best_child
                item["children"].append(child_item)
            return item

        return build(self.tree, 0, None), shown, limited

    @staticmethod
    def _value_text(node: Node) -> str:
        if node.pruned:
            return "PRUNED"
        return f"{node.value:.2f}"

    @staticmethod
    def _title_text(item) -> str:
        node = item["node"]
        if node is None:
            return "..."
        if item["parent"] is None:
            return "R"
        return str(node.move)

    def draw_tree(self, _event=None) -> None:
        max_depth = None if self.depth.get() == "Full tree" else int(self.depth.get().split()[1])
        tree, shown, limited = self._visible_tree(max_depth)
        self.canvas.delete("all")
        cursor = 0
        positions = []
        x_positions = {}
        max_level = 0

        def layout(item):
            nonlocal cursor, max_level
            level = item["level"]
            max_level = max(max_level, level)
            child_positions = [layout(child) for child in item["children"]]
            if child_positions:
                x = (child_positions[0] + child_positions[-1]) / 2
            else:
                x = self.MARGIN + self.NODE_WIDTH / 2 + cursor * (self.NODE_WIDTH + self.X_GAP)
                cursor += 1
            y = self.MARGIN + level * self.Y_GAP
            positions.append((item, x, y))
            x_positions[id(item)] = x
            return x

        layout(tree)
        for item, x, y in positions:
            for child in item["children"]:
                child_x = x_positions[id(child)]
                child_y = y + self.NODE_HEIGHT / 2
                self.canvas.create_line(
                    x, child_y, child_x, child_y + self.Y_GAP - self.NODE_HEIGHT,
                    fill="#8a99ad", width=1.5,
                )

        colors = {
            NodeType.MAX: ("#dcecff", "#2763a5"),
            NodeType.MIN: ("#ffe5e5", "#b4414a"),
            NodeType.CHANCE: ("#fff1c9", "#a67400"),
        }
        for item, x, y in positions:
            node = item["node"]
            if node is None:
                fill, outline = "#eef0f3", "#8993a1"
                title, detail = "...", ""
            else:
                fill, outline = colors[node.type]
                title = self._title_text(item)
                detail = self._value_text(node)
                if node.prob is not None:
                    detail = f"{node.prob:.0%} {detail}"
                if node.children and max_depth is not None and item["level"] >= max_depth:
                    detail += " +"
                if item["best"]:
                    outline = "#24834a"
            x1, y1 = x - self.NODE_WIDTH / 2, y - self.NODE_HEIGHT / 2
            x2, y2 = x + self.NODE_WIDTH / 2, y + self.NODE_HEIGHT / 2
            if node is None or node.type is NodeType.CHANCE:
                self.canvas.create_oval(x1, y1, x2, y2, fill=fill, outline=outline, width=2)
            elif node.type is NodeType.MAX:
                self.canvas.create_polygon(
                    x, y1, x2, y2, x1, y2, fill=fill, outline=outline, width=2,
                )
            else:
                self.canvas.create_polygon(
                    x1, y1, x2, y1, x, y2, fill=fill, outline=outline, width=2,
                )
            if node is not None and node.type in (NodeType.MAX, NodeType.MIN):
                if node.type is NodeType.MAX:
                    title_y, detail_y = y2 - 12, y2 - 31
                    title_width = self.NODE_WIDTH * 12 / self.NODE_HEIGHT - 4
                    detail_width = self.NODE_WIDTH * 31 / self.NODE_HEIGHT - 8
                else:
                    title_y, detail_y = y1 + 12, y1 + 34
                    title_width = self.NODE_WIDTH * 12 / self.NODE_HEIGHT - 4
                    detail_width = self.NODE_WIDTH * 34 / self.NODE_HEIGHT - 8
            else:
                title_y, detail_y = y - 8, y + 10
                title_width = detail_width = self.NODE_WIDTH - 22

            self.canvas.create_text(
                x, title_y, text=title, fill="#192638", font=("Segoe UI", 7, "bold"),
                width=max(1, title_width),
            )
            if detail:
                self.canvas.create_text(
                    x, detail_y, text=detail, fill="#34445a", font=("Segoe UI", 6),
                    width=max(1, detail_width),
                )

        width = max(self.canvas.winfo_width(), self.MARGIN * 2 + cursor * (self.NODE_WIDTH + self.X_GAP))
        height = self.MARGIN * 2 + max_level * self.Y_GAP + self.NODE_HEIGHT
        self.canvas.configure(scrollregion=(0, 0, width, height))
        note = f"{shown:,} nodes drawn"
        if limited:
            note += f" (display limit: {self.MAX_VISIBLE_NODES:,})"
        elif max_depth is not None:
            note += f" through depth {max_depth}"
        else:
            note += " (full tree)"
        self.summary.configure(text=note)

    def close(self) -> None:
        self.on_close()
        self.destroy()