"""core/validators.py 的单元测试：覆盖空值、非法字符等边界。"""

import unittest

from core.validators import (
    EmptyInputError,
    InvalidDigitError,
    NegativeNumberError,
    UnsupportedBaseError,
    normalize,
    validate,
)


class NormalizeTests(unittest.TestCase):
    """正常输入的规范化行为。"""

    def test_strips_spaces_and_uppercases_hex(self):
        self.assertEqual(normalize("  ff  ", 16), "FF")
        self.assertEqual(normalize("dEaD", 16), "DEAD")

    def test_removes_leading_zeros(self):
        self.assertEqual(normalize("001101", 2), "1101")
        self.assertEqual(normalize("0000", 10), "0")

    def test_validate_returns_none_on_success(self):
        self.assertIsNone(validate("1010", 2))
        self.assertIsNone(validate("777", 8))

    def test_none_is_treated_as_empty(self):
        with self.assertRaises(EmptyInputError):
            normalize(None, 10)


class ValidationErrorTests(unittest.TestCase):
    """非法输入必须抛出具体异常，并带中文说明。"""

    def test_empty_string(self):
        with self.assertRaises(EmptyInputError) as ctx:
            normalize("", 10)
        self.assertIn("请输入数值", str(ctx.exception))

    def test_blank_string(self):
        with self.assertRaises(EmptyInputError):
            normalize("   ", 10)

    def test_invalid_digit_reports_position(self):
        with self.assertRaises(InvalidDigitError) as ctx:
            normalize("102", 2)
        error = ctx.exception
        self.assertEqual(error.index, 2)
        self.assertEqual(error.char, "2")
        self.assertEqual(error.base, 2)
        self.assertIn("第 3 个字符", str(error))
        self.assertIn("二进制", str(error))

    def test_invalid_letter_in_hex(self):
        with self.assertRaises(InvalidDigitError) as ctx:
            normalize("1G", 16)
        self.assertEqual(ctx.exception.index, 1)

    def test_internal_space_is_invalid(self):
        with self.assertRaises(InvalidDigitError) as ctx:
            normalize("1 01", 2)
        self.assertEqual(ctx.exception.index, 1)

    def test_negative_number_not_supported_yet(self):
        with self.assertRaises(NegativeNumberError) as ctx:
            normalize("-1101", 2)
        self.assertIn("P2", str(ctx.exception))

    def test_plus_sign_is_invalid(self):
        with self.assertRaises(InvalidDigitError) as ctx:
            normalize("+5", 10)
        self.assertEqual(ctx.exception.index, 0)

    def test_unsupported_base(self):
        for base in (3, 7, 36):
            with self.subTest(base=base):
                with self.assertRaises(UnsupportedBaseError):
                    normalize("10", base)

    def test_decimal_rejects_hex_letter(self):
        with self.assertRaises(InvalidDigitError):
            normalize("1A", 10)


if __name__ == "__main__":
    unittest.main()
