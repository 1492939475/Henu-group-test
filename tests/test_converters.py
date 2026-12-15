"""core/converters.py 的单元测试，覆盖需求文档 9.1 节用例。"""

import unittest

from core.converters import convert, convert_steps
from core.models import Phase
from core.validators import EmptyInputError, InvalidDigitError

BASES = (2, 8, 10, 16)
FORMAT_CODE = {2: "b", 8: "o", 10: "d", 16: "X"}


def to_text(value: int, base: int) -> str:
    """按进制生成基准数字串（与 Python 内置行为对齐）。"""
    return format(value, FORMAT_CODE[base])


class BasicConversionTests(unittest.TestCase):
    """需求文档 9.1 中的单点用例。"""

    def test_tc01_binary_to_decimal(self):
        result = convert("1101", 2, 10)
        self.assertEqual(result.result, "13")
        self.assertEqual(result.value, 13)
        self.assertEqual(result.cross_results[8], "15")
        self.assertEqual(result.cross_results[16], "D")
        self.assertEqual(result.steps[-1].expression, "1101B = 13D")

    def test_tc01_parse_steps_use_horner_rule(self):
        steps = convert("1101", 2, 10).steps
        self.assertEqual([s.phase for s in steps[:4]], [Phase.PARSE] * 4)
        self.assertIs(steps[-1].phase, Phase.RESULT)
        self.assertEqual(
            [s.expression for s in steps[:4]],
            ["0 × 2 + 1 = 1", "1 × 2 + 1 = 3", "3 × 2 + 0 = 6", "6 × 2 + 1 = 13"],
        )
        self.assertEqual([s.index for s in steps], [1, 2, 3, 4, 5])

    def test_tc02_decimal_to_binary(self):
        steps = convert("13", 10, 2).steps
        divmod_steps = [s for s in steps if s.phase is Phase.DIVMOD]
        self.assertEqual(len(divmod_steps), 4)
        self.assertEqual(divmod_steps[0].expression, "13 ÷ 2 = 6 … 1")
        self.assertEqual(divmod_steps[-1].expression, "1 ÷ 2 = 0 … 1")
        self.assertEqual(steps[-1].expression, "13D = 1101B")
        self.assertIn("逆序", steps[-1].note)

    def test_tc03_decimal_to_hex_letters(self):
        self.assertEqual(convert("255", 10, 16).result, "FF")

    def test_tc04_binary_to_hex_grouping(self):
        result = convert("1101", 2, 16)
        self.assertEqual(result.result, "D")
        group_steps = [s for s in result.steps if s.phase is Phase.GROUP]
        self.assertEqual(len(group_steps), 1)
        self.assertEqual(group_steps[0].expression, "1101B = DH")
        self.assertIn("4 位一组", group_steps[0].note)

    def test_tc05_binary_to_octal_grouping(self):
        result = convert("1101", 2, 8)
        self.assertEqual(result.result, "15")
        first = result.steps[0]
        self.assertIs(first.phase, Phase.GROUP)
        self.assertEqual(first.digits, "001101")
        self.assertIn("3 位一组", first.note)

    def test_tc06_zero_returns_zero(self):
        for base in BASES:
            with self.subTest(base=base):
                result = convert("0", 10, base)
                self.assertEqual(result.result, "0")
                self.assertEqual(len(result.steps), 1)
                self.assertIs(result.steps[0].phase, Phase.RESULT)
                self.assertIn("输入为 0", result.steps[0].note)

    def test_tc07_leading_zeros_ignored(self):
        result = convert("001101", 2, 10)
        self.assertEqual(result.result, "13")
        self.assertEqual(result.source_text, "1101")
        self.assertEqual(result.steps[0].digits, "1101")

    def test_tc11_multi_step_division(self):
        result = convert("100001", 2, 10)
        self.assertEqual(result.result, "33")
        self.assertEqual(result.cross_results[8], "41")
        self.assertEqual(result.cross_results[16], "21")

    def test_tc09_empty_input_raises(self):
        with self.assertRaises(EmptyInputError):
            convert("   ", 10, 2)

    def test_tc08_invalid_digit_raises(self):
        with self.assertRaises(InvalidDigitError) as ctx:
            convert("102", 2, 10)
        self.assertEqual(ctx.exception.index, 2)

    def test_same_base_keeps_value(self):
        result = convert("0013", 10, 10)
        self.assertEqual(result.source_text, "13")
        self.assertEqual(result.result, "13")
        self.assertEqual(len(result.steps), 1)

    def test_octal_and_hex_to_binary(self):
        self.assertEqual(convert("15", 8, 2).result, "1101")
        self.assertEqual(convert("D", 16, 2).result, "1101")
        self.assertEqual(convert("ff", 16, 2).result, "11111111")

    def test_steps_only_helper(self):
        steps = convert_steps("1101", 2, 10)
        self.assertEqual(len(steps), 5)
        self.assertEqual(steps[-1].expression, "1101B = 13D")


class AllCombinationTests(unittest.TestCase):
    """TC-12：12 种组合与 Python 内置结果逐一对拍。"""

    SAMPLES = (0, 1, 2, 3, 7, 8, 13, 63, 64, 255, 1024, 65535, 2 ** 63 - 1)

    def test_all_combinations_match_builtin(self):
        for src in BASES:
            for dst in BASES:
                for value in self.SAMPLES:
                    text = to_text(value, src)
                    with self.subTest(src=src, dst=dst, value=value):
                        result = convert(text, src, dst)
                        self.assertEqual(result.result, to_text(value, dst))
                        self.assertEqual(result.value, value)
                        self.assertEqual(result.cross_results[dst], result.result)

    def test_step_indices_are_sequential(self):
        for src in BASES:
            for dst in BASES:
                steps = convert(to_text(255, src), src, dst).steps
                with self.subTest(src=src, dst=dst):
                    self.assertEqual(
                        [s.index for s in steps], list(range(1, len(steps) + 1))
                    )

    def test_group_route_equals_decimal_route(self):
        for value in (1, 13, 255, 4095, 65535):
            with self.subTest(value=value):
                bits = to_text(value, 2)
                self.assertEqual(convert(bits, 2, 8).result, to_text(value, 8))
                self.assertEqual(convert(bits, 2, 16).result, to_text(value, 16))
                self.assertEqual(convert(to_text(value, 8), 8, 2).result, bits)
                self.assertEqual(convert(to_text(value, 16), 16, 2).result, bits)

    def test_binary_100_to_decimal(self):
        """二进制 100 应转换为十进制 4。"""
        self.assertEqual(convert("100", 2, 10).result, "4")

if __name__ == "__main__":
    unittest.main()
