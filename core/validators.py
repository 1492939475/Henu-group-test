"""输入校验与异常定义。

算法层与界面层通过这里的异常类型沟通：界面捕获 ConverterError 后
显示中文提示；若为 InvalidDigitError，还可定位并高亮出错字符。
"""

BASE_NAMES = {2: "二进制", 8: "八进制", 10: "十进制", 16: "十六进制"}
BASE_SUFFIX = {2: "B", 8: "O", 10: "D", 16: "H"}
DIGIT_SETS = {2: "01", 8: "01234567", 10: "0123456789", 16: "0123456789ABCDEF"}


class ConverterError(ValueError):
    """项目内所有可预期错误的基类，界面据此弹出中文提示。"""


class EmptyInputError(ConverterError):
    """输入为空或只有空格。"""


class UnsupportedBaseError(ConverterError):
    """进制不在 2 / 8 / 10 / 16 之内。"""


class NegativeNumberError(ConverterError):
    """负数属于 P2 扩展功能，当前版本明确拒绝并给出提示。"""


class InvalidDigitError(ConverterError):
    """字符不在源进制允许的字符集内，并记录出错位置。"""

    def __init__(self, text: str, base: int, index: int, char: str) -> None:
        self.text = text
        self.base = base
        self.index = index
        self.char = char
        super().__init__(
            f"第 {index + 1} 个字符 {char!r} 不是合法的{BASE_NAMES[base]}数字"
            f"（{BASE_NAMES[base]}只允许 {DIGIT_SETS[base]}）"
        )


def check_base(base: int) -> None:
    """确认进制受支持，否则抛出 UnsupportedBaseError。"""
    if base not in DIGIT_SETS:
        raise UnsupportedBaseError(f"不支持的进制 {base}，仅支持 2、8、10、16")


def normalize(text: str, base: int) -> str:
    """校验并规范化输入，返回去前导零的大写数字串。

    校验失败时抛出相应的 ConverterError 子类，调用方不必再判断返回值。
    """
    check_base(base)
    if text is None:
        raise EmptyInputError("请输入数值")
    cleaned = str(text).strip()
    if not cleaned:
        raise EmptyInputError("请输入数值，不能只输入空格")
    first = cleaned[0]
    if first == "-":
        raise NegativeNumberError("当前版本暂不支持负数（计划在 P2 扩展）")
    if first == "+":
        raise InvalidDigitError(cleaned, base, 0, first)
    upper = cleaned.upper()
    allowed = DIGIT_SETS[base]
    for index, char in enumerate(upper):
        if char not in allowed:
            raise InvalidDigitError(cleaned, base, index, cleaned[index])
    return upper.lstrip("0") or "0"


def validate(text: str, base: int) -> None:
    """按需求文档约定校验输入：成功返回 None，失败抛出异常。"""
    normalize(text, base)
