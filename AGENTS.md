# 项目指令

## 硬规则（必须遵守）
- `Project_Requirements_and_Design.md` 是需求依据，只读，不要修改它的内容。
- 所有 Python 代码只使用标准库 `tkinter`；禁止 PyQt / PySide / 任何第三方 GUI 库。
- 禁止 `pip install` 任何包，保证评委机器上零依赖可运行。
- 核心转换逻辑 `core/converters.py` 不得 `import tkinter`，必须与界面完全解耦。
- 禁止自动执行 `git commit` / `git push`；提交由各成员手工完成，AI 只负责改文件。

## 验证方式（重要）
- 逻辑正确性：`python -m unittest discover -s tests -v` 必须全绿。
- 语法与导入：`python -c "import core.converters"`。
- 界面冒烟测试：`Start-Process python main.py; Start-Sleep 3; Stop-Process -Name python`
  ⚠️ 不要直接前台运行 `python main.py`——`mainloop()` 是阻塞调用，会挂死终端。

## 代码风格
- 所有 `.py` 文件写中文注释，函数级中文 docstring。
- 函数名 / 变量名用英文，注释与界面文字用中文。
- 单个函数不超过 60 行，超过就拆。
- 新增说明文档统一放 `docs/`。

## 沟通
- 全程用中文回答。
- 改动超过 2 个文件时，先列改动清单等我确认，再动手。