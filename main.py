"""程序入口：创建主窗口并启动 Tkinter 事件循环。"""

from ui.app import ConverterApp


def main() -> None:
    """创建演示器窗口并进入主循环。"""
    app = ConverterApp()
    app.mainloop()


if __name__ == "__main__":
    main()
