# 多进制转换过程可视化演示器

> 《计算机与专业基础研讨》第 2 章「进位计数制 · 基数与位权 · 进制间转换」小组项目
> Python + Tkinter 桌面可视化演示程序
> 项目组：别点我们组

把「二进制 / 八进制 / 十进制 / 十六进制」之间的转换从静态公式变成**可单步、可回退、可自动播放**的动态过程：位权展开、除基取余竖式、二↔八 / 二↔十六分组映射都会同步画在界面上，右侧日志实时记录每一步的数学含义。

![运行截图](assets/screenshot.png)

## 功能特性

| 编号 | 功能 | 状态 |
| ---- | ---- | ---- |
| F1 | 输入数值，下拉选择源进制与目标进制 | ✅ 已实现 |
| F2 | 按源进制校验字符集，非法输入给出中文提示并定位出错字符 | ✅ 已实现 |
| F3 | 分步演示转换过程，最终给出结果 | ✅ 已实现 |
| F4 | 上一步 / 下一步 / 自动播放（0.3～2.0 秒/步可调） | ✅ 已实现 |
| F5 | 位权展开可视化（位序、位权、取值、累计过程） | ✅ 已实现 |
| F6 | 二↔八（3 位一组）、二↔十六（4 位一组）分组映射演示 | ✅ 已实现 |
| F7 | 右侧步骤日志，只记录已执行的步骤并高亮当前步 | ✅ 已实现 |
| F8 | 2 / 8 / 10 / 16 四种进制结果对照 | ✅ 已实现 |
| F9 | 循环复用，无需重启程序即可连续转换 | ✅ 已实现 |
| F10 | 负数、小数（乘基取整法） | ⏳ P2，暂未实现 |

支持的 12 种进制组合全部可用；分组快捷法的结果会在运行时与「经十进制中转」的结果互校，不一致会直接抛错。

## 环境要求

- **Python 3.10 及以上**（官方安装包自带 `tkinter`，Windows 安装时保持默认勾选即可）；
- **零第三方依赖**：仅使用标准库 `tkinter` / `ttk` / `dataclasses` / `unittest`，**不需要 `pip install` 任何东西**；
- 已在 Windows + Python 3.14.11 + Tcl/Tk 9.0.5 上验证，同时兼容 Python 3.12 + Tcl/Tk 8.6。

## 快速开始

```bash
# 1. 检查 Python 版本（要求 3.10+）
python --version

# 2. 启动程序（无需安装依赖）
python main.py
```

使用步骤：

1. 在「数值」框输入要转换的数（十六进制可输入大写或小写字母）；
2. 选择「源进制」和「目标进制」；
3. 点击「开始转换」进入第一步，再用「下一步」「上一步」或「自动播放」逐步观看；
4. 底部结果栏会同时给出 B / O / D / H 四种进制的结果，右侧日志记录每一步的算式。

## 运行测试

```bash
python -m unittest discover -s tests -v
```

预期输出 30 个用例全部通过（当前结果：`Ran 30 tests ... OK`）。测试覆盖需求文档 9.1 节的 TC-01～TC-12，包括 12 种进制组合与 Python 内置 `int()/format()` 的逐一对拍、零值、前导零、非法字符、空输入与分组双路径一致性。

## 项目结构

```
Henu-group-test/
├── main.py                     # 程序入口
├── core/                       # 核心算法层（不依赖 tkinter）
│   ├── __init__.py
│   ├── models.py               # Phase / StepRecord / ConversionResult
│   ├── validators.py           # 输入校验与异常体系
│   └── converters.py           # 位权展开、除基取余、分组快捷法
├── ui/                         # 界面层
│   ├── __init__.py
│   ├── theme.py                # 配色、字体、ttk 样式
│   ├── widgets.py              # 位权表、演示画布、步骤日志
│   └── app.py                  # 主窗口与回放控制
├── tests/
│   ├── test_converters.py      # 算法与全组合对拍
│   └── test_validators.py      # 输入校验边界
├── assets/
│   ├── flow.png                # 位权展开原理图
│   └── screenshot.png          # 运行截图
├── docs/
│   ├── test-report.md          # 测试报告
│   └── legacy-v1-c-language.md # 初版 C 语言方案（仅存档）
├── Project_Requirements_and_Design.md
├── AI_Prompts_Log.md           # AI 结对编程记录
├── README.md
└── .gitignore
```

## 核心算法

| 算法 | 用途 | 要点 |
| ---- | ---- | ---- |
| 位权展开法 | 任意进制 → 十进制 | 按霍纳法则 `acc = acc × b + d` 从高位到低位累加，逐步记录 acc |
| 除基取余法 | 十进制 → 任意进制 | 循环 `divmod`，余数低位在前，界面用箭头提示「逆序读取」 |
| 分组快捷法 | 二进制 ↔ 八 / 十六进制 | 自右向左每 3 / 4 位一组映射；结果与十进制中转结果互校 |

算法层只产出 `list[StepRecord]`（含中文说明与高亮位置），界面层只负责播放，二者通过数据契约解耦，因此 `core/` 的单元测试可以在无图形环境下运行。

## 已知限制

- 负数与小数属于 P2 扩展功能，当前版本会给出明确的中文提示而不是崩溃；
- 超过 64 位的数值可以正常计算，但暂未额外提示「仅供教学演示」；
- 仅支持 2 / 8 / 10 / 16 四种进制，不做 36 进制等通用扩展；
- 演示过程与结果均保存在内存中，程序退出后不持久化。

## 仓库地址

本项目托管于 GitHub：<https://github.com/1492939475/Henu-group-test>

仓库包含完整的提交历史、分支记录与 Pull Request 记录，可直接查看各成员的协作过程。

## 协作规范

提交信息遵循 `type(scope): 中文简述`，例如 `feat(core): 实现除基取余算法并输出分步记录`；代码进入 `main` 前需经过 Pull Request 与至少一名组员 Review。

### 合并冲突演练记录

- **冲突文件**：`ui/theme.py` 第 10 行 `WINDOW_SUBTITLE`
- **制造方式**：宋雨彤（分支 `conflict/song`）与张淑涵（分支 `conflict/zhang`）基于同一提交 `408439b` 分别修改同一行。先合并张淑涵的 PR #5 后，宋雨彤的 PR #6 立即提示 “This branch has conflicts that must be resolved”。
- **解决方式**：宋雨彤本地执行 `git fetch origin` 与 `git rebase origin/main`，在 VS Code 中识别 `<<<<<<< HEAD` 冲突标记，与张淑涵协商后统一保留「配套教材《计算机与专业基础研讨》第 2 章 · 2/8/10/16 进制相互转换」，删除标记后执行 `git add ui/theme.py`、`git rebase --continue`，再执行 `git push --force-with-lease`，PR #6 顺利合并。
- **证据截图**：

  ![PR 冲突提示](assets/conflict-pr.png)

  ![VS Code 冲突标记](assets/conflict-vscode.png)

  ![提交图谱](assets/conflict-graph.png)

## 贡献者

| 姓名 | 组内角色 | 主要交付物 |
| ---- | ---- | ---- |
| 管锦明 | 项目经理 / 文档负责人 | 需求与设计文档、README、进度统筹、Code Review |
| 高蒙 | 核心算法工程师 | `core/converters.py`、`core/models.py` 三个算法实现 |
| 李秀铮 | 校验与质量工程师 | `core/validators.py`、异常体系、`tests/` 与测试报告 |
| 宋雨彤 | UI / 交互设计师 | `ui/app.py`、`ui/theme.py`、`ui/widgets.py` 与交互回放 |
| 张淑涵 | Git 协作 / 演示负责人 | 仓库与分支规范、冲突演练记录、演示视频与提交材料 |

## 相关文档

- [项目需求与设计文档](Project_Requirements_and_Design.md)
- [测试报告](docs/test-report.md)
- [AI 结对编程记录](AI_Prompts_Log.md)

## 开源协议

本项目基于 [MIT License](https://opensource.org/licenses/MIT) 开源，欢迎用于课程学习与教学演示。

## 我的测试记录

- 2026-12-13 在 Windows 上运行 `python main.py`，程序正常启动。
- 输入 `1101`（二进制）转十进制，分 5 步，结果为 `13`，与手算一致。
- 运行 `python -m unittest discover -s tests -v`，31 个用例全部通过并显示 OK。
