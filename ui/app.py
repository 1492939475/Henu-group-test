"""主窗口：布局、事件绑定与分步回放控制。"""

import tkinter as tk
from tkinter import messagebox, ttk

from core.converters import convert
from core.models import ConversionResult, StepRecord
from core.validators import BASE_SUFFIX, ConverterError, InvalidDigitError
from ui import theme
from ui.widgets import StepLog, VisualCanvas, WeightTable

BASE_CHOICES = ("二进制", "八进制", "十进制", "十六进制")
NAME_TO_BASE = dict(zip(BASE_CHOICES, (2, 8, 10, 16)))


class ConverterApp(tk.Tk):
    """进制转换过程可视化演示器的主窗口。"""

    def __init__(self):
        super().__init__()
        self.title(theme.WINDOW_TITLE)
        self.geometry(theme.WINDOW_SIZE)
        self.minsize(*theme.WINDOW_MIN_SIZE)
        theme.apply_theme(self)
        self.result: ConversionResult | None = None
        self.steps: list[StepRecord] = []
        self.pos = -1
        self._auto_job = None
        self._playing = False
        self._build_ui()
        self._update_buttons()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # ---------- 界面搭建 ----------
    def _build_ui(self):
        """按“顶栏 / 主体 / 底栏”三段搭建窗口。"""
        self._build_header()
        self._build_footer()
        self._build_body()

    def _build_header(self):
        """深色顶栏：标题与副标题。"""
        header = tk.Frame(self, bg=theme.COLORS["header_bg"], height=88)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)
        tk.Label(header, text=theme.WINDOW_TITLE, bg=theme.COLORS["header_bg"],
                 fg=theme.COLORS["header_text"],
                 font=theme.FONT_TITLE).pack(anchor="w", padx=24, pady=(14, 0))
        tk.Label(header, text=theme.WINDOW_SUBTITLE, bg=theme.COLORS["header_bg"],
                 fg=theme.COLORS["header_sub"],
                 font=theme.FONT_SUBTITLE).pack(anchor="w", padx=26, pady=(2, 0))

    def _build_footer(self):
        """底栏：结果对照与状态提示。"""
        footer = tk.Frame(self, bg=theme.COLORS["panel"], height=56,
                          highlightthickness=1,
                          highlightbackground=theme.COLORS["divider"])
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)
        inner = ttk.Frame(footer, style="Panel.TFrame", padding=(20, 0))
        inner.pack(fill="both", expand=True)
        self.result_label = ttk.Label(inner, text="结果：—", style="Result.TLabel")
        self.result_label.pack(side="left")
        self.status_label = ttk.Label(inner, text="就绪", style="Status.TLabel")
        self.status_label.pack(side="right")

    def _build_body(self):
        """主体：左侧控制与演示，右侧位权表与日志。"""
        body = ttk.Frame(self, padding=(16, 12, 16, 12))
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=3)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(0, weight=1)
        left = ttk.Frame(body)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        left.columnconfigure(0, weight=1)
        left.rowconfigure(1, weight=1)
        right = ttk.Frame(body)
        right.grid(row=0, column=1, sticky="nsew")
        right.columnconfigure(0, weight=1)
        right.rowconfigure(1, weight=1)
        self._build_control(left)
        self._build_visual(left)
        self._build_weight(right)
        self._build_log(right)

    def _build_control(self, parent):
        """控制中心：数值、进制选择、播放按钮与速度。"""
        card = ttk.LabelFrame(parent, text=" 控制中心 ", padding=(14, 10, 14, 12))
        card.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        card.columnconfigure(1, weight=1)
        ttk.Label(card, text="数值", style="Panel.TLabel").grid(row=0, column=0, sticky="w")
        self.entry_var = tk.StringVar(value="1101")
        self.entry = tk.Entry(card, textvariable=self.entry_var, font=theme.FONT_MONO,
                              relief="flat", bg="#FFFFFF", fg=theme.COLORS["text"],
                              insertbackground=theme.COLORS["text"],
                              highlightthickness=1,
                              highlightbackground=theme.COLORS["panel_border"],
                              highlightcolor=theme.COLORS["accent"])
        self.entry.grid(row=0, column=1, columnspan=4, sticky="ew",
                        padx=(10, 0), ipady=5)
        self.entry.bind("<Return>", lambda _event: self._on_start())
        ttk.Label(card, text="源进制", style="Panel.TLabel").grid(
            row=1, column=0, sticky="w", pady=(10, 0))
        self.src_var = tk.StringVar(value=BASE_CHOICES[0])
        self.src_box = ttk.Combobox(card, textvariable=self.src_var,
                                    values=BASE_CHOICES, state="readonly", width=9)
        self.src_box.grid(row=1, column=1, sticky="w", padx=(10, 0), pady=(10, 0))
        ttk.Label(card, text="目标进制", style="Panel.TLabel").grid(
            row=1, column=2, sticky="w", padx=(18, 0), pady=(10, 0))
        self.dst_var = tk.StringVar(value=BASE_CHOICES[2])
        self.dst_box = ttk.Combobox(card, textvariable=self.dst_var,
                                    values=BASE_CHOICES, state="readonly", width=9)
        self.dst_box.grid(row=1, column=3, sticky="w", padx=(10, 0), pady=(10, 0))
        self._build_actions(card)
        self._build_speed(card)

    def _build_actions(self, card):
        """开始、上一步、下一步、自动播放四个按钮。"""
        bar = ttk.Frame(card, style="Panel.TFrame")
        bar.grid(row=2, column=0, columnspan=5, sticky="ew", pady=(12, 4))
        self.start_btn = ttk.Button(bar, text="开始转换", style="Accent.TButton",
                                    command=self._on_start)
        self.prev_btn = ttk.Button(bar, text="上一步", command=self._on_prev)
        self.next_btn = ttk.Button(bar, text="下一步", command=self._on_next)
        self.auto_btn = ttk.Button(bar, text="自动播放", command=self._toggle_auto)
        self.start_btn.pack(side="left")
        for button in (self.prev_btn, self.next_btn, self.auto_btn):
            button.pack(side="left", padx=(8, 0))

    def _build_speed(self, card):
        """自动播放速度滑杆。"""
        speed = ttk.Frame(card, style="Panel.TFrame")
        speed.grid(row=3, column=0, columnspan=5, sticky="ew", pady=(6, 0))
        ttk.Label(speed, text="播放速度", style="Panel.TLabel").pack(side="left")
        self.speed_var = tk.DoubleVar(value=1.0)
        self.speed_scale = ttk.Scale(speed, from_=0.3, to=2.0,
                                     variable=self.speed_var,
                                     command=self._on_speed)
        self.speed_scale.pack(side="left", fill="x", expand=True, padx=10)
        self.speed_label = ttk.Label(speed, text="1.0 秒/步",
                                     style="Muted.TLabel", width=10)
        self.speed_label.pack(side="left")

    def _build_visual(self, parent):
        """转换过程可视化画布。"""
        card = ttk.LabelFrame(parent, text=" 转换过程可视化 ", padding=(10, 6))
        card.grid(row=1, column=0, sticky="nsew")
        card.rowconfigure(0, weight=1)
        card.columnconfigure(0, weight=1)
        self.visual = VisualCanvas(card)
        self.visual.grid(row=0, column=0, sticky="nsew")

    def _build_weight(self, parent):
        """右侧位权对照表。"""
        card = ttk.LabelFrame(parent, text=" 位权对照表 ", padding=(8, 4))
        card.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        self.weight = WeightTable(card)
        self.weight.pack(fill="x")

    def _build_log(self, parent):
        """右侧步骤日志。"""
        card = ttk.LabelFrame(parent, text=" 转换步骤日志 ", padding=(4, 4))
        card.grid(row=1, column=0, sticky="nsew")
        card.rowconfigure(0, weight=1)
        card.columnconfigure(0, weight=1)
        self.log = StepLog(card)
        self.log.grid(row=0, column=0, sticky="nsew")

    # ---------- 交互逻辑 ----------
    def _on_start(self):
        """读取输入并计算完整转换结果，随后自动播第一步。"""
        text = self.entry_var.get()
        try:
            result = convert(text, NAME_TO_BASE[self.src_var.get()],
                             NAME_TO_BASE[self.dst_var.get()])
        except InvalidDigitError as exc:
            self._show_error(str(exc))
            self._focus_error(text, exc.index)
            return
        except ConverterError as exc:
            self._show_error(str(exc))
            return
        self._stop_auto()
        self.result = result
        self.steps = list(result.steps)
        self.pos = -1
        self.log.reset()
        self.visual.render(result, self.steps, -1)
        self.weight.show(result, None)
        self.result_label.configure(text="结果：" + self._result_text(result))
        self.status_label.configure(text=f"就绪（共 {len(self.steps)} 步）",
                                    foreground=theme.COLORS["accent"])
        self._update_buttons()
        self._on_next()

    def _on_next(self):
        """前进一个步骤，并在最后一步提示完成。"""
        if self.result is None or self.pos + 1 >= len(self.steps):
            return
        self.pos += 1
        self._render_current()
        if self.pos + 1 >= len(self.steps):
            self._stop_auto()
            self.status_label.configure(text=f"转换完成（共 {len(self.steps)} 步）",
                                        foreground=theme.COLORS["success"])
        else:
            self.status_label.configure(
                text=f"第 {self.pos + 1} / {len(self.steps)} 步",
                foreground=theme.COLORS["accent"])
        self._update_buttons()

    def _on_prev(self):
        """回退一个步骤；回到起点时清空日志。"""
        if self.result is None or self.pos < 0:
            return
        self._stop_auto()
        self.pos -= 1
        if self.pos < 0:
            self._reset_playback()
        else:
            self._render_current()
            self.status_label.configure(
                text=f"第 {self.pos + 1} / {len(self.steps)} 步",
                foreground=theme.COLORS["accent"])
        self._update_buttons()

    def _render_current(self):
        """把当前步骤同步到画布、位权表和日志。"""
        step = self.steps[self.pos]
        self.visual.render(self.result, self.steps, self.pos)
        self.weight.show(self.result, step)
        self.log.refresh(self.steps[: self.pos + 1], self.pos)

    def _reset_playback(self):
        """清空演示状态，回到“就绪”画面。"""
        self.pos = -1
        self.log.reset()
        self.visual.render(self.result, self.steps, -1)
        self.weight.show(self.result, None)
        if self.result is not None:
            self.status_label.configure(text=f"就绪（共 {len(self.steps)} 步）",
                                        foreground=theme.COLORS["accent"])
        self._update_buttons()

    def _toggle_auto(self):
        """切换自动播放 / 暂停；已播完则从头重放。"""
        if self._playing:
            self._stop_auto()
            return
        if self.result is None or not self.steps:
            return
        if self.pos + 1 >= len(self.steps):
            self._reset_playback()
        self._playing = True
        self.auto_btn.configure(text="暂停")
        self._auto_tick()

    def _auto_tick(self):
        """自动播放的定时回调，按当前速度推进步骤。"""
        if not self._playing:
            return
        self._auto_job = None
        self._on_next()
        if self._playing:
            self._auto_job = self.after(self._speed_ms(), self._auto_tick)

    def _stop_auto(self):
        """停止自动播放并取消已排队的定时任务。"""
        self._playing = False
        if self._auto_job is not None:
            try:
                self.after_cancel(self._auto_job)
            except tk.TclError:
                pass
            self._auto_job = None
        self.auto_btn.configure(text="自动播放")

    def _speed_ms(self):
        """把“秒/步”换算成毫秒，并设下限防止过快。"""
        return max(200, int(self.speed_var.get() * 1000))

    def _on_speed(self, value):
        """速度滑杆回调：同步显示当前速度。"""
        self.speed_label.configure(text=f"{float(value):.1f} 秒/步")

    def _update_buttons(self):
        """根据播放位置刷新按钮可用状态。"""
        self.prev_btn.configure(state="normal" if self.pos >= 0 else "disabled")
        self.next_btn.configure(
            state="normal" if self.pos + 1 < len(self.steps) else "disabled")
        self.auto_btn.configure(state="normal" if self.steps else "disabled")

    def _result_text(self, result):
        """拼出“1101B = 13D = 15O = DH”形式的对照结果，过长时截断。"""
        text = " = ".join(f"{result.cross_results[base]}{BASE_SUFFIX[base]}"
                          for base in (2, 8, 10, 16))
        return text if len(text) <= 52 else text[:50] + "…"

    def _show_error(self, message):
        """弹出中文错误提示，并在状态栏标红。"""
        self.status_label.configure(text="输入有误，请检查数值后重试",
                                    foreground=theme.COLORS["danger"])
        messagebox.showwarning("输入有误", message, parent=self)

    def _focus_error(self, text, index):
        """把输入框光标移到出错字符并选中它。"""
        if not isinstance(text, str) or not text:
            return
        offset = len(text) - len(text.lstrip())
        start = min(max(offset + index, 0), len(text) - 1)
        self.entry.focus_set()
        self.entry.icursor(start)
        self.entry.selection_range(start, start + 1)

    def _on_close(self):
        """关闭窗口前先停掉自动播放。"""
        self._stop_auto()
        self.destroy()
