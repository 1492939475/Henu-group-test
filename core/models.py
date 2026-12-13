"""转换过程的数据模型。

本模块只包含纯数据结构，供 core/ 算法层产出、ui/ 界面层消费，
不依赖任何界面库，保证算法与界面彻底解耦。
"""

from dataclasses import dataclass
from enum import Enum


class Phase(Enum):
    """转换过程所处的阶段。"""

    PARSE = "解析"          # 源进制 → 十进制（位权展开）
    DIVMOD = "除基取余"      # 十进制 → 目标进制
    GROUP = "分组映射"       # 二 ↔ 八 / 二 ↔ 十六
    RESULT = "结果"


@dataclass(frozen=True)
class StepRecord:
    """转换过程中的一步，界面按此逐帧回放。

    前 7 个字段与《项目需求与设计文档》5.3 节保持一致；
    position / digits 是给界面高亮用的附加定位信息。
    """

    index: int                      # 步序号，从 1 开始
    phase: Phase                    # 所属阶段
    expression: str                 # 数学表达式，如 "13 ÷ 10 = 1 … 3"
    quotient: int | None = None     # 商（仅除基取余阶段有值）
    remainder: int | None = None    # 余数（仅除基取余阶段有值）
    digit: str | None = None        # 与当前步对应的字符
    note: str = ""                  # 中文说明，直接显示在日志面板
    position: int | None = None     # 当前处理的字符位置（从 0 开始）
    digits: str = ""                # 本步对应的规范化数字串


@dataclass(frozen=True)
class ConversionResult:
    """一次完整转换的产物：结果、全部步骤与四种进制对照。"""

    source_text: str                # 规范化后的输入数字串（已去前导零）
    src_base: int                   # 源进制
    dst_base: int                   # 目标进制
    value: int                      # 十进制中间值
    result: str                     # 目标进制结果
    steps: tuple[StepRecord, ...]   # 供界面逐帧回放的步骤
    cross_results: dict[int, str]   # {2/8/10/16: 对应进制字符串}
