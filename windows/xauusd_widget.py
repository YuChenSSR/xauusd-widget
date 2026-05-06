#!/usr/bin/env python3
"""
XAUUSD 桌面浮窗 - 实时显示伦敦金现货价格
数据源: https://api.gold-api.com/price/XAU (免费、无需 Key)
依赖: 仅标准库 (tkinter + urllib)
用法: python3 xauusd_widget.py
"""

import json
import sys
import time
import threading
import tkinter as tk
from urllib.request import urlopen, Request
from urllib.error import URLError

API_URL = "https://api.gold-api.com/price/XAU"
REFRESH_SEC = 5            # 刷新间隔 (秒)
REQUEST_TIMEOUT = 4        # 单次请求超时 (秒)

# 跨平台字体选择：macOS 用 SF 系列，Windows 用 Segoe / Consolas
if sys.platform == "darwin":
    FONT_UI, FONT_MONO = "SF Pro Display", "SF Mono"
elif sys.platform.startswith("win"):
    FONT_UI, FONT_MONO = "Segoe UI", "Consolas"
else:
    FONT_UI, FONT_MONO = "DejaVu Sans", "DejaVu Sans Mono"


def fetch_price():
    """拉取最新金价。失败时返回 (None, 错误字符串)。"""
    req = Request(API_URL, headers={"User-Agent": "xauusd-widget/1.0"})
    try:
        with urlopen(req, timeout=REQUEST_TIMEOUT) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return float(data["price"]), None
    except (URLError, ValueError, KeyError, TimeoutError) as e:
        return None, str(e)


class GoldWidget:
    def __init__(self, root):
        self.root = root
        self.last_price = None

        # 窗口外观: 无边框, 始终置顶, 半透明
        root.title("XAUUSD")
        root.overrideredirect(True)              # 去掉系统标题栏
        root.attributes("-topmost", True)        # 始终置顶
        root.attributes("-alpha", 0.88)          # 透明度
        root.configure(bg="#0d1117")
        root.geometry("+80+80")                  # 初始位置

        # 主容器
        frame = tk.Frame(root, bg="#0d1117", padx=14, pady=10)
        frame.pack()

        # 标题行 (含关闭按钮)
        top = tk.Frame(frame, bg="#0d1117")
        top.pack(fill="x")
        tk.Label(top, text="XAU/USD", fg="#facc15", bg="#0d1117",
                 font=(FONT_UI, 11, "bold")).pack(side="left")
        tk.Button(top, text="✕", command=root.destroy, bd=0,
                  fg="#888", bg="#0d1117", activebackground="#0d1117",
                  activeforeground="#f55", font=("Helvetica", 10),
                  cursor="hand2").pack(side="right")

        # 价格
        self.price_var = tk.StringVar(value="加载中...")
        self.price_label = tk.Label(frame, textvariable=self.price_var,
                                    fg="#e6edf3", bg="#0d1117",
                                    font=(FONT_MONO, 22, "bold"))
        self.price_label.pack(anchor="w", pady=(2, 0))

        # 涨跌
        self.delta_var = tk.StringVar(value="—")
        self.delta_label = tk.Label(frame, textvariable=self.delta_var,
                                    fg="#9ca3af", bg="#0d1117",
                                    font=(FONT_MONO, 10))
        self.delta_label.pack(anchor="w")

        # 更新时间
        self.time_var = tk.StringVar(value="")
        tk.Label(frame, textvariable=self.time_var, fg="#6b7280",
                 bg="#0d1117", font=(FONT_MONO, 9)).pack(anchor="w", pady=(4, 0))

        # 拖拽支持 (按住任意空白处拖动)
        for w in (frame, top, self.price_label, self.delta_label):
            w.bind("<Button-1>", self._start_drag)
            w.bind("<B1-Motion>", self._on_drag)

        # 启动后台刷新
        self._stop = False
        threading.Thread(target=self._loop, daemon=True).start()

    # ---------- 拖拽 ----------
    def _start_drag(self, e):
        self._drag_x, self._drag_y = e.x, e.y

    def _on_drag(self, e):
        x = self.root.winfo_x() + e.x - self._drag_x
        y = self.root.winfo_y() + e.y - self._drag_y
        self.root.geometry(f"+{x}+{y}")

    # ---------- 数据刷新 ----------
    def _loop(self):
        while not self._stop:
            price, err = fetch_price()
            self.root.after(0, self._render, price, err)
            time.sleep(REFRESH_SEC)

    def _render(self, price, err):
        if price is None:
            self.price_var.set("— —")
            self.delta_var.set(f"网络错误")
            self.delta_label.config(fg="#f87171")
            return

        # 价格
        self.price_var.set(f"${price:,.2f}")

        # 与上次相比的涨跌
        if self.last_price is not None:
            diff = price - self.last_price
            if diff > 0:
                self.delta_var.set(f"▲ +{diff:.2f}")
                self.delta_label.config(fg="#4ade80")
                self.price_label.config(fg="#4ade80")
            elif diff < 0:
                self.delta_var.set(f"▼ {diff:.2f}")
                self.delta_label.config(fg="#f87171")
                self.price_label.config(fg="#f87171")
            else:
                self.delta_var.set("─ 持平")
                self.delta_label.config(fg="#9ca3af")
                self.price_label.config(fg="#e6edf3")
        else:
            self.delta_var.set("首次报价")
            self.delta_label.config(fg="#9ca3af")

        self.last_price = price
        self.time_var.set("更新 " + time.strftime("%H:%M:%S"))


def main():
    root = tk.Tk()
    GoldWidget(root)
    root.mainloop()


if __name__ == "__main__":
    main()
