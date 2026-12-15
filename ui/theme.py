"""配色、字体与 ttk 样式定义。

界面层统一从本模块取颜色和字体，避免各文件散落魔法值。
"""

import tkinter as tk
from tkinter import ttk

WINDOW_TITLE = "多进制转换过程可视化演示器"
WINDOW_SUBTITLE = "配套教材《计算机与专业基础研讨》第 2 章 · 2/8/10/16 进制相互转换"
WINDOW_SIZE = "1100x720"
WINDOW_MIN_SIZE = (980, 660)

COLORS = {
    "header_bg": "#1F2937",
    "header_text": "#F9FAFB",
    "header_sub": "#9CA3AF",
    "bg": "#F1F5F9",
    "panel": "#FFFFFF",
    "panel_border": "#E2E8F0",
    "text": "#1F2937",
    "muted": "#64748B",
    "accent": "#2563EB",
    "accent_dark": "#1D4ED8",
    "accent_soft": "#DBEAFE",
    "highlight": "#FEF3C7",
    "highlight_border": "#F59E0B",
    "success": "#059669",
    "danger": "#DC2626",
    "divider": "#CBD5E1",
}

FONT_BASE = ("Microsoft YaHei", 10)
FONT_SMALL = ("Microsoft YaHei", 9)
FONT_BOLD = ("Microsoft YaHei", 10, "bold")
FONT_SECTION = ("Microsoft YaHei", 11, "bold")
FONT_TITLE = ("Microsoft YaHei", 17, "bold")
FONT_SUBTITLE = ("Microsoft YaHei", 10)
FONT_MONO = ("Consolas", 13)
FONT_MONO_SMALL = ("Consolas", 10)
FONT_MONO_BOLD = ("Consolas", 15, "bold")
FONT_DIGIT = ("Consolas", 22, "bold")
FONT_RESULT = ("Consolas", 15, "bold")


def apply_theme(root: tk.Tk) -> None:
    """把统一配色与字体写入 ttk 样式表，并切换为 clam 主题。"""
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    root.configure(bg=COLORS["bg"])
    style.configure(".", font=FONT_BASE, background=COLORS["bg"],
                    foreground=COLORS["text"])
    style.configure("TFrame", background=COLORS["bg"])
    style.configure("Panel.TFrame", background=COLORS["panel"])
    style.configure("TLabel", background=COLORS["bg"], foreground=COLORS["text"])
    style.configure("Panel.TLabel", background=COLORS["panel"],
                    foreground=COLORS["text"])
    style.configure("Muted.TLabel", background=COLORS["panel"],
                    foreground=COLORS["muted"], font=FONT_SMALL)
    style.configure("Result.TLabel", background=COLORS["panel"],
                    foreground=COLORS["accent"], font=FONT_RESULT)
    style.configure("Status.TLabel", background=COLORS["panel"],
                    foreground=COLORS["muted"], font=FONT_BOLD)
    style.configure("TLabelframe", background=COLORS["panel"],
                    bordercolor=COLORS["panel_border"], relief="solid",
                    borderwidth=1)
    style.configure("TLabelframe.Label", background=COLORS["panel"],
                    foreground=COLORS["muted"], font=FONT_SECTION)
    style.configure("TButton", padding=(12, 6), background="#E2E8F0",
                    foreground=COLORS["text"], borderwidth=0)
    style.map("TButton", background=[("pressed", "#CBD5E1"),
                                     ("active", "#E9EEF5"),
                                     ("disabled", "#F1F5F9")],
              foreground=[("disabled", "#94A3B8")])
    style.configure("Accent.TButton", background=COLORS["accent"],
                    foreground="#FFFFFF", font=FONT_BOLD, padding=(16, 8))
    style.map("Accent.TButton",
              background=[("pressed", COLORS["accent_dark"]),
                          ("active", COLORS["accent_dark"]),
                          ("disabled", "#93C5FD")],
              foreground=[("disabled", "#EFF6FF")])
    style.configure("TEntry", fieldbackground="#FFFFFF", padding=6)
    style.configure("TCombobox", padding=4)
    style.configure("TScale", background=COLORS["panel"])
    style.configure("TScrollbar", background="#CBD5E1",
                    troughcolor=COLORS["panel"], borderwidth=0)
