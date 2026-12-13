"""自绘可视化组件：位权对照表、算法演示画布与步骤日志。"""

import tkinter as tk
from tkinter import ttk

from core.models import Phase
from core.validators import BASE_NAMES, BASE_SUFFIX
from ui import theme


def _window(total: int, focus: int | None, limit: int) -> tuple[int, int]:
    """计算要展示的下标区间，超长数字串以当前位置为中心开窗。"""
    if total <= limit:
        return 0, total
    if focus is None:
        focus = total - 1
    focus = min(max(focus, 0), total - 1)
    start = max(0, min(focus - limit // 2, total - limit))
    return start, start + limit


class WeightTable(tk.Canvas):
    """位权对照表：显示源进制每一位的位序、位权与取值。"""

    MAX_CELLS = 16

    def __init__(self, master, **kwargs):
        super().__init__(master, bg=theme.COLORS["panel"], highlightthickness=0,
                         height=176, width=320, **kwargs)
        self._result = None
        self._step = None
        self.bind("<Configure>", lambda _event: self._redraw())

    def show(self, result, step):
        """更新数据并重绘；step 为 None 表示只显示静态对照表。"""
        self._result = result
        self._step = step
        self._redraw()

    def _focus(self):
        """把当前步骤换算成源数字串中的字符下标。"""
        if self._step is None or self._step.position is None:
            return None
        if self._step.phase is Phase.DIVMOD:
            return len(self._result.source_text) - 1 - self._step.position
        if self._step.phase is Phase.PARSE:
            return self._step.position
        return None

    def _redraw(self):
        self.delete("all")
        width = max(self.winfo_width(), 340)
        if self._result is None:
            self.create_text(16, 22, anchor="nw", text="位权对照表 · 等待转换",
                             fill=theme.COLORS["muted"], font=theme.FONT_SMALL)
            return
        digits = self._result.source_text
        base = self._result.src_base
        start, end = _window(len(digits), self._focus(), self.MAX_CELLS)
        visible = digits[start:end]
        cell = min(56.0, (width - 76) / max(len(visible), 1))
        x0 = 64.0
        self.create_text(14, 10, anchor="nw",
                         text=f"源进制：{BASE_NAMES[base]} · 基数 {base}",
                         font=theme.FONT_SMALL, fill=theme.COLORS["muted"])
        self._draw_highlight(x0, cell, start, end)
        if cell < 36:
            self.create_text(x0, 80, anchor="w", text="（位数较多，位权从略）",
                             font=theme.FONT_SMALL, fill=theme.COLORS["muted"])
        for row, (label, y) in enumerate((("位序", 46), ("位权", 80), ("取值", 120))):
            self.create_text(14, y, anchor="w", text=label,
                             font=theme.FONT_SMALL, fill=theme.COLORS["muted"])
            for i in range(len(visible)):
                pos = start + i
                cx = x0 + i * cell + cell / 2
                if row == 0:
                    text, font, fill = (str(len(digits) - 1 - pos),
                                        theme.FONT_MONO_SMALL, theme.COLORS["text"])
                elif row == 1:
                    if cell < 36:
                        continue
                    exp = len(digits) - 1 - pos
                    weight = base ** exp
                    text = str(weight) if len(str(weight)) <= 5 else f"{base}^{exp}"
                    font, fill = theme.FONT_MONO_SMALL, theme.COLORS["muted"]
                else:
                    text, font, fill = (digits[pos], ("Consolas", 15, "bold"),
                                        theme.COLORS["accent"])
                self.create_text(cx, y, text=text, font=font, fill=fill)
        self._draw_ellipsis(x0, cell, start, end, len(digits))
        self.create_text(14, 148, anchor="w",
                         text="位权 = 基数 ^ 位序，取值 × 位权 即该位的十进制贡献",
                         font=theme.FONT_SMALL, fill=theme.COLORS["muted"])

    def _draw_highlight(self, x0, cell, start, end):
        """用琥珀色底纹标出当前位。"""
        focus = self._focus()
        if focus is None or not (start <= focus < end):
            return
        col = focus - start
        self.create_rectangle(x0 + col * cell + 2, 30,
                              x0 + (col + 1) * cell - 2, 138,
                              fill=theme.COLORS["highlight"],
                              outline=theme.COLORS["highlight_border"])

    def _draw_ellipsis(self, x0, cell, start, end, total):
        """数字串过长被截断时画省略号。"""
        if start > 0:
            self.create_text(x0 - 6, 120, anchor="e", text="…",
                             font=theme.FONT_MONO, fill=theme.COLORS["muted"])
        if end < total:
            self.create_text(x0 + (end - start) * cell + 6, 120, anchor="w",
                             text="…", font=theme.FONT_MONO,
                             fill=theme.COLORS["muted"])


class VisualCanvas(tk.Canvas):
    """算法演示画布：按当前步骤绘制位权展开、竖式、分组或结果。"""

    MAX_CELLS = 12
    MAX_ROWS = 5

    def __init__(self, master, **kwargs):
        super().__init__(master, bg=theme.COLORS["panel"], highlightthickness=0,
                         height=320, width=520, **kwargs)
        self._result = None
        self._steps: list = []
        self._pos = -1
        self.bind("<Configure>", lambda _event: self._redraw())

    def render(self, result, steps, pos):
        """根据当前步骤重绘画布；pos 为 -1 时显示占位提示。"""
        self._result = result
        self._steps = list(steps)
        self._pos = pos
        self._redraw()

    def _redraw(self):
        self.delete("all")
        width = max(self.winfo_width(), 520)
        height = max(self.winfo_height(), 300)
        if self._result is None or self._pos < 0 or not self._steps:
            self._placeholder(width, height)
            return
        step = self._steps[self._pos]
        if step.phase is Phase.PARSE:
            self._draw_parse(step, width)
        elif step.phase is Phase.DIVMOD:
            self._draw_divmod(step, width)
        elif step.phase is Phase.GROUP:
            self._draw_group(step, width)
        else:
            self._draw_result(step, width)
        self._draw_step_bar(step, width, height)

    def _placeholder(self, width, height):
        """未开始或已复位时的提示文字。"""
        self.create_text(width / 2, height / 2 - 14,
                         text="点击「开始转换」开始分步演示",
                         font=theme.FONT_SECTION, fill=theme.COLORS["muted"])
        self.create_text(width / 2, height / 2 + 20,
                         text="支持「上一步」「下一步」与「自动播放」",
                         font=theme.FONT_SMALL, fill=theme.COLORS["muted"])

    def _title(self, text):
        """画布左上角的小标题。"""
        self.create_text(24, 14, anchor="nw", text=text,
                         font=theme.FONT_SECTION, fill=theme.COLORS["text"])

    def _draw_step_bar(self, step, width, height):
        """底部步骤进度条。"""
        self.create_line(18, height - 30, width - 18, height - 30,
                         fill=theme.COLORS["divider"])
        self.create_text(20, height - 14, anchor="w",
                         text=f"第 {self._pos + 1} / {len(self._steps)} 步 · {step.phase.value}",
                         font=theme.FONT_SMALL, fill=theme.COLORS["muted"])

    def _draw_window_marks(self, x0, cell, start, end, total, y):
        """在开窗展示的数字串两端补省略号。"""
        if start > 0:
            self.create_text(x0 - 6, y, anchor="e", text="…",
                             font=theme.FONT_MONO, fill=theme.COLORS["muted"])
        if end < total:
            self.create_text(x0 + (end - start) * cell + 6, y, anchor="w",
                             text="…", font=theme.FONT_MONO,
                             fill=theme.COLORS["muted"])

    def _draw_parse(self, step, width):
        """位权展开：高位到低位逐位累加。"""
        base = self._result.src_base
        digits = step.digits
        total = len(digits)
        start, end = _window(total, step.position, self.MAX_CELLS)
        visible = digits[start:end]
        self._title(f"位权展开法：{BASE_NAMES[base]} → 十进制")
        cell = min(66.0, (width - 88) / max(len(visible), 1))
        x0, top = 44.0, 58.0
        for i, char in enumerate(visible):
            pos = start + i
            x = x0 + i * cell
            active = pos == step.position
            self.create_rectangle(
                x + 2, top, x + cell - 4, top + 58,
                fill=theme.COLORS["accent_soft"] if active else theme.COLORS["panel"],
                outline=theme.COLORS["accent"] if active else theme.COLORS["panel_border"],
                width=2 if active else 1,
            )
            self.create_text(x + cell / 2, top + 29, text=char,
                             font=theme.FONT_DIGIT, fill=theme.COLORS["text"])
            exp = total - 1 - pos
            weight = base ** exp
            weight_text = (f"{base}^{exp} = {weight}" if len(str(weight)) <= 5
                           else f"{base}^{exp}")
            self.create_text(x + cell / 2, top + 76, text=weight_text,
                             font=theme.FONT_MONO_SMALL, fill=theme.COLORS["muted"])
            contribution = (f"{int(char, base)}×{weight}" if len(str(weight)) <= 5
                            else f"{int(char, base)}×{base}^{exp}")
            self.create_text(x + cell / 2, top + 98, text=contribution,
                             font=theme.FONT_MONO_SMALL, fill=theme.COLORS["accent"])
        self._draw_window_marks(x0, cell, start, end, total, top + 29)
        self.create_text(width / 2, top + 132, text=f"累计：{step.expression}",
                         font=theme.FONT_MONO_BOLD, fill=theme.COLORS["accent"])
        self.create_text(24, top + 160, anchor="nw", text=step.note,
                         width=width - 48, font=theme.FONT_SMALL,
                         fill=theme.COLORS["muted"])

    def _draw_divmod(self, step, width):
        """除基取余：竖式与“余数逆序”箭头。"""
        executed = self._steps[: self._pos + 1]
        rows = [item for item in executed if item.phase is Phase.DIVMOD]
        current = len(rows) - 1
        start = max(0, len(rows) - self.MAX_ROWS)
        end = len(rows)
        self._title(f"除基取余法：十进制 → {BASE_NAMES[self._result.dst_base]}")
        top, row_h = 52.0, 32.0
        for i in range(start, end):
            row = rows[i]
            y = top + (i - start) * row_h
            if row is step:
                self.create_rectangle(20, y - 14, width - 96, y + 14,
                                      fill=theme.COLORS["accent_soft"],
                                      outline=theme.COLORS["accent"])
            self.create_text(30, y, anchor="w", text=row.expression,
                             font=theme.FONT_MONO, fill=theme.COLORS["text"])
            self.create_text(width - 66, y, anchor="center", text=row.digit,
                             font=theme.FONT_MONO_BOLD, fill=theme.COLORS["accent"])
        self._draw_arrow(top, row_h, start, end, width)
        summary = " ".join(row.digit for row in rows[: current + 1])
        self.create_text(24, top + self.MAX_ROWS * row_h + 16, anchor="nw",
                         text=f"已得到低位（从下往上读）：{summary or '—'}",
                         font=theme.FONT_MONO_SMALL, fill=theme.COLORS["accent"])
        self.create_text(24, top + self.MAX_ROWS * row_h + 42, anchor="nw",
                         text=step.note, width=width - 48,
                         font=theme.FONT_SMALL, fill=theme.COLORS["muted"])

    def _draw_arrow(self, top, row_h, start, end, width):
        """在余数列右侧画一根向上的箭头，提示逆序读取。"""
        x = width - 30
        y_top = top + 4
        y_bottom = top + (end - start - 1) * row_h + 4
        self.create_line(x, y_bottom, x, y_top, width=2, arrow="last",
                         fill=theme.COLORS["highlight_border"])
        self.create_text(x, y_bottom + 18, anchor="ne",
                         text="余数从下往上读",
                         font=theme.FONT_SMALL,
                         fill=theme.COLORS["highlight_border"])

    def _draw_group(self, step, width):
        """分组快捷法：位组与目标字符的映射卡片。"""
        result = self._result
        rows = [item for item in self._steps if item.phase is Phase.GROUP]
        current = next((i for i, item in enumerate(rows) if item is step), 0)
        if result.src_base == 2:
            size = 3 if result.dst_base == 8 else 4
            padded = rows[0].digits
            pairs = [(padded[i * size:(i + 1) * size], rows[i].digit)
                     for i in range(len(rows))]
            self._title(f"分组快捷法：二进制 → {BASE_NAMES[result.dst_base]}"
                        f"（自右向左每 {size} 位一组）")
        else:
            size = 3 if result.src_base == 8 else 4
            digits = rows[0].digits
            pairs = [(f"{digits[i]}{BASE_SUFFIX[result.src_base]}", rows[i].digit)
                     for i in range(len(rows))]
            self._title(f"分组快捷法：{BASE_NAMES[result.src_base]} → 二进制"
                        f"（每位展开为 {size} 位）")
        limit = 6
        start = max(0, min(current - limit // 2, len(pairs) - limit))
        end = min(len(pairs), start + limit)
        card_w = min(150.0, (width - 72) / max(end - start, 1) - 12)
        for i in range(start, end):
            left, right = pairs[i]
            x = 36 + (i - start) * (card_w + 12)
            y = 66.0
            active = rows[i] is step
            self.create_rectangle(
                x, y, x + card_w, y + 78,
                fill=theme.COLORS["accent_soft"] if active else theme.COLORS["panel"],
                outline=theme.COLORS["accent"] if active else theme.COLORS["panel_border"],
                width=2 if active else 1,
            )
            self.create_text(x + card_w / 2, y + 26, text=left,
                             font=theme.FONT_MONO, fill=theme.COLORS["text"])
            self.create_text(x + card_w / 2, y + 56, text=f"→ {right}",
                             font=theme.FONT_MONO_BOLD, fill=theme.COLORS["accent"])
        if start > 0:
            self.create_text(28, 105, anchor="e", text="…",
                             font=theme.FONT_MONO, fill=theme.COLORS["muted"])
        if end < len(pairs):
            self.create_text(36 + (end - start) * (card_w + 12) - 6, 105,
                             anchor="w", text="…", font=theme.FONT_MONO,
                             fill=theme.COLORS["muted"])
        self.create_text(width / 2, 186, text=f"快捷法结果：{result.result}",
                         font=theme.FONT_MONO_BOLD, fill=theme.COLORS["accent"])
        self.create_text(24, 212, anchor="nw", text=step.note, width=width - 48,
                         font=theme.FONT_SMALL, fill=theme.COLORS["muted"])

    def _draw_result(self, step, width):
        """最终结果与四种进制对照（纵向排列，兼容超长数值）。"""
        result = self._result
        self._title("转换完成")
        length = len(step.expression)
        font_size = 24 if length <= 28 else 16 if length <= 56 else 12
        self.create_text(width / 2, 82, text=step.expression, width=width - 80,
                         font=("Consolas", font_size, "bold"),
                         fill=theme.COLORS["accent"])
        bases = (2, 8, 10, 16)
        longest = max(len(result.cross_results[base]) for base in bases)
        value_font = 13 if longest <= 40 else 10
        top, row_h = 128.0, 28.0
        for i, base in enumerate(bases):
            y = top + i * row_h
            if base == result.dst_base:
                self.create_rectangle(32, y - 13, width - 32, y + 13,
                                      fill=theme.COLORS["accent_soft"],
                                      outline=theme.COLORS["accent"])
            self.create_text(48, y, anchor="w", text=BASE_NAMES[base],
                             font=theme.FONT_SMALL, fill=theme.COLORS["muted"])
            self.create_text(width - 48, y, anchor="e",
                             text=result.cross_results[base],
                             font=("Consolas", value_font, "bold"),
                             fill=theme.COLORS["text"])
        self.create_text(24, top + len(bases) * row_h + 8, anchor="nw",
                         text=step.note, width=width - 48,
                         font=theme.FONT_SMALL, fill=theme.COLORS["muted"])


class StepLog(ttk.Frame):
    """转换步骤日志：只展示已执行的步骤，并高亮当前步。"""

    def __init__(self, master):
        super().__init__(master, style="Panel.TFrame", padding=(6, 4))
        self.text = tk.Text(self, wrap="word", relief="flat", bd=0,
                            bg=theme.COLORS["panel"], fg=theme.COLORS["text"],
                            font=theme.FONT_SMALL, padx=8, pady=6,
                            state="disabled", cursor="arrow",
                            width=1, height=8, spacing1=2, spacing3=2)
        scroll = ttk.Scrollbar(self, orient="vertical", command=self.text.yview)
        self.text.configure(yscrollcommand=scroll.set)
        self.text.grid(row=0, column=0, sticky="nsew")
        scroll.grid(row=0, column=1, sticky="ns")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)
        self.text.tag_configure("head", foreground=theme.COLORS["accent"],
                                font=theme.FONT_BOLD)
        self.text.tag_configure("phase", foreground=theme.COLORS["muted"],
                                font=theme.FONT_SMALL)
        self.text.tag_configure("expr", foreground=theme.COLORS["text"],
                                font=theme.FONT_MONO_SMALL)
        self.text.tag_configure("note", foreground=theme.COLORS["muted"],
                                font=theme.FONT_SMALL)
        self.text.tag_configure("current", background=theme.COLORS["accent_soft"],
                                lmargin1=6, lmargin2=6)
        self.reset()

    def reset(self):
        """清空日志并显示占位提示。"""
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        self.text.insert("end", "尚未开始转换。\n"
                                "点击「开始转换」后，每一步的数学含义会实时记录在这里。",
                         "note")
        self.text.configure(state="disabled")

    def refresh(self, executed, current):
        """按已执行步骤重建日志，并高亮当前步。"""
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        for index, step in enumerate(executed):
            block_start = self.text.index("end-1c")
            self.text.insert("end", f"Step {step.index}  ", "head")
            self.text.insert("end", f"[{step.phase.value}]\n", "phase")
            self.text.insert("end", f"    {step.expression}\n", "expr")
            self.text.insert("end", f"    {step.note}\n\n", "note")
            block_end = self.text.index("end-1c")
            if index == current:
                self.text.tag_add("current", block_start, block_end)
                self.text.yview(block_start)
        self.text.configure(state="disabled")
