"""三个核心转换算法（位权展开、除基取余、分组快捷法）。

全部是纯函数：输入数字串与进制，输出 ConversionResult（含分步记录）。
本模块不依赖 tkinter，可在无图形环境下独立测试。
"""

from dataclasses import replace

from core.models import ConversionResult, Phase, StepRecord
from core.validators import BASE_NAMES, BASE_SUFFIX, check_base, normalize

_DIGITS = "0123456789ABCDEF"
_GROUP_SIZE = {8: 3, 16: 4}          # 二进制 ↔ 八 / 十六 的分组位数


def _digit_char(value: int, base: int) -> str:
    """把 0 ≤ value < base 的数值转成对应字符。"""
    return _DIGITS[value]


def _with_indices(steps: list[StepRecord]) -> list[StepRecord]:
    """为步骤统一编号，序号从 1 开始。"""
    return [replace(step, index=i + 1) for i, step in enumerate(steps)]


def _cross_results(value: int) -> dict[int, str]:
    """用 Python 内置格式化生成四种进制的对照结果。"""
    return {
        2: format(value, "b"),
        8: format(value, "o"),
        10: str(value),
        16: format(value, "X"),
    }


def parse_to_decimal(digits: str, base: int) -> tuple[int, list[StepRecord]]:
    """位权展开法：源进制 → 十进制，逐位累加并记录每步。

    演示采用霍纳法则 acc = acc × b + d，与 Σ dᵢ × bⁱ 等价。
    """
    acc = 0
    steps: list[StepRecord] = []
    total = len(digits)
    for pos, char in enumerate(digits):
        digit = int(char, base)
        weight = total - 1 - pos
        prev = acc
        acc = prev * base + digit
        steps.append(
            StepRecord(
                index=0,
                phase=Phase.PARSE,
                expression=f"{prev} × {base} + {digit} = {acc}",
                digit=char,
                note=(
                    f"第 {pos + 1} 位是 {char}，位权 {base}^{weight}；"
                    f"累加后十进制为 {acc}"
                ),
                position=pos,
                digits=digits,
            )
        )
    return acc, steps


def decimal_to_base(value: int, base: int) -> tuple[str, list[StepRecord]]:
    """除基取余法：十进制 → base 进制，返回结果串与步骤（低位在前）。"""
    if value == 0:
        return "0", []
    steps: list[StepRecord] = []
    digits: list[str] = []
    n = value
    place = 0
    while n > 0:
        quotient, remainder = divmod(n, base)
        char = _digit_char(remainder, base)
        digits.append(char)
        steps.append(
            StepRecord(
                index=0,
                phase=Phase.DIVMOD,
                expression=f"{n} ÷ {base} = {quotient} … {remainder}",
                quotient=quotient,
                remainder=remainder,
                digit=char,
                note=(
                    f"商 {quotient}，余数 {remainder}；余数 {char} 是结果的"
                    f"第 {place + 1} 位（低位在前，最后需逆序读取）"
                ),
                position=place,
            )
        )
        n = quotient
        place += 1
    return "".join(reversed(digits)), steps


def group_binary_to_base(digits: str, dst_base: int) -> tuple[str, list[StepRecord]]:
    """分组快捷法：二进制 → 八 / 十六进制，自右向左分组映射。"""
    size = _GROUP_SIZE[dst_base]
    pad = (-len(digits)) % size
    padded = "0" * pad + digits
    chars: list[str] = []
    steps: list[StepRecord] = []
    for offset in range(0, len(padded), size):
        chunk = padded[offset:offset + size]
        char = _digit_char(int(chunk, 2), dst_base)
        chars.append(char)
        steps.append(
            StepRecord(
                index=0,
                phase=Phase.GROUP,
                expression=f"{chunk}B = {char}{BASE_SUFFIX[dst_base]}",
                digit=char,
                note=f"自右向左每 {size} 位一组，{chunk} 映射为 {char}",
                position=offset // size,
                digits=padded,
            )
        )
    return "".join(chars), steps


def group_base_to_binary(digits: str, src_base: int) -> tuple[str, list[StepRecord]]:
    """分组快捷法：八 / 十六进制 → 二进制，每位展开为固定位数。"""
    size = _GROUP_SIZE[src_base]
    pieces: list[str] = []
    steps: list[StepRecord] = []
    for pos, char in enumerate(digits):
        piece = format(int(char, src_base), f"0{size}b")
        pieces.append(piece)
        steps.append(
            StepRecord(
                index=0,
                phase=Phase.GROUP,
                expression=f"{char}{BASE_SUFFIX[src_base]} = {piece}B",
                digit=piece,
                note=f"{BASE_NAMES[src_base]}的 {char} 展开为 {size} 位二进制 {piece}",
                position=pos,
                digits=digits,
            )
        )
    return "".join(pieces).lstrip("0") or "0", steps


def _needs_group(src_base: int, dst_base: int) -> bool:
    """判断是否为二 ↔ 八 / 二 ↔ 十六的分组快捷法场景。"""
    return (src_base == 2 and dst_base in (8, 16)) or (
        dst_base == 2 and src_base in (8, 16)
    )


def _group_convert(
    digits: str, src_base: int, dst_base: int, value: int
) -> tuple[str, list[StepRecord]]:
    """执行分组快捷法，并与经十进制中转的结果互校（运行时自检）。"""
    if src_base == 2:
        result, steps = group_binary_to_base(digits, dst_base)
    else:
        result, steps = group_base_to_binary(digits, src_base)
    expected = _cross_results(value)[dst_base]
    if result != expected:
        raise AssertionError(
            f"分组快捷法结果 {result} 与经十进制中转结果 {expected} 不一致"
        )
    return result, steps


def _result_step(
    digits: str, src_base: int, dst_base: int, value: int, result: str
) -> StepRecord:
    """构造最后的“结果”步骤，并附四种进制对照说明。"""
    cross = _cross_results(value)
    table = "  ".join(f"{text}{BASE_SUFFIX[base]}" for base, text in sorted(cross.items()))
    if value == 0:
        note = f"输入为 0，直接返回 0；四种进制对照：{table}"
    elif src_base == dst_base:
        note = f"源进制与目标进制相同，结果即输入本身；四种进制对照：{table}"
    elif _needs_group(src_base, dst_base):
        note = f"分组快捷法结果与经十进制中转结果一致；四种进制对照：{table}"
    elif dst_base == 10:
        note = f"位权展开逐位累加得到 {result}；四种进制对照：{table}"
    else:
        note = f"余数逆序读取得到 {result}；四种进制对照：{table}"
    return StepRecord(
        index=0,
        phase=Phase.RESULT,
        expression=f"{digits}{BASE_SUFFIX[src_base]} = {result}{BASE_SUFFIX[dst_base]}",
        note=note,
        digits=digits,
    )


def convert(text: str, src_base: int, dst_base: int) -> ConversionResult:
    """把 text 从 src_base 转换到 dst_base，返回结果与完整分步记录。"""
    check_base(src_base)
    check_base(dst_base)
    digits = normalize(text, src_base)
    value, parse_steps = parse_to_decimal(digits, src_base)
    if digits == "0":
        result, steps = "0", []
    elif src_base == dst_base:
        result, steps = digits, []
    elif _needs_group(src_base, dst_base):
        result, steps = _group_convert(digits, src_base, dst_base, value)
    else:
        # 十进制源不必再做位权展开，十进制目标也不必再做除基取余
        steps = [] if src_base == 10 else list(parse_steps)
        if dst_base == 10:
            result = str(value)
        else:
            result, div_steps = decimal_to_base(value, dst_base)
            steps = steps + div_steps
    steps.append(_result_step(digits, src_base, dst_base, value, result))
    return ConversionResult(
        source_text=digits,
        src_base=src_base,
        dst_base=dst_base,
        value=value,
        result=result,
        steps=tuple(_with_indices(steps)),
        cross_results=_cross_results(value),
    )


def convert_steps(text: str, src_base: int, dst_base: int) -> list[StepRecord]:
    """简化接口（需求文档 6.2 约定）：只返回步骤列表。"""
    return list(convert(text, src_base, dst_base).steps)
