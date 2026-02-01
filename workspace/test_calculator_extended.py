"""
扩展测试 Calculator Skill
测试边界情况和错误处理
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "calculator" / "scripts"))

from calculate import calculate


def test_basic_operations():
    """测试基本运算"""
    print("\n=== Basic Operations ===")
    tests = [
        ("12 * 122", 1464),
        ("100 / 4", 25),
        ("2 ** 10", 1024),
        ("(10 + 5) * 2", 30),
        ("100 % 7", 2),
    ]
    for expr, expected in tests:
        result = calculate(expr)
        status = "[PASS]" if result == expected else "[FAIL]"
        print(f"{status} {expr:20s} = {result}")


def test_edge_cases():
    """测试边界情况"""
    print("\n=== Edge Cases ===")
    tests = [
        ("0 + 0", 0),
        ("1 * 1", 1),
        ("100 / 1", 100),
        ("10 ** 0", 1),
        ("-5 + 10", 5),
        ("-10 * -2", 20),
    ]
    for expr, expected in tests:
        result = calculate(expr)
        status = "[PASS]" if result == expected else "[FAIL]"
        print(f"{status} {expr:20s} = {result}")


def test_complex_expressions():
    """测试复杂表达式"""
    print("\n=== Complex Expressions ===")
    tests = [
        ("(10 + 20) * (5 - 2)", 90),
        ("100 / (2 + 3)", 20),
        ("2 ** 3 * 4", 32),
        ("(10 + 5) / 3", 5),
        ("50 % 12 + 10", 12),
    ]
    for expr, expected in tests:
        result = calculate(expr)
        status = "[PASS]" if result == expected else "[FAIL]"
        print(f"{status} {expr:30s} = {result}")


def test_error_handling():
    """测试错误处理"""
    print("\n=== Error Handling ===")
    error_tests = [
        ("100 / 0", "Division by zero"),
        ("", "Empty expression"),
        ("10 + abc", "Invalid character"),
        ("10 & 5", "Invalid character"),
        ("import os", "Invalid character"),
    ]
    for expr, expected_error in error_tests:
        try:
            result = calculate(expr)
            print(f"[FAIL] {expr:20s} should raise error but got: {result}")
        except Exception as e:
            if expected_error in str(e):
                print(f"[PASS] {expr:20s} raised expected error: {e}")
            else:
                print(f"[FAIL] {expr:20s} raised unexpected error: {e}")


def test_user_example():
    """测试用户提供的示例"""
    print("\n=== User Example ===")
    expr = "12 * 122"
    result = calculate(expr)
    expected = 1464
    status = "[PASS]" if result == expected else "[FAIL]"
    print(f"{status} {expr:20s} = {result} (expected: {expected})")


if __name__ == "__main__":
    print("=" * 60)
    print("Extended Calculator - Skill Test")
    print("=" * 60)

    test_basic_operations()
    test_edge_cases()
    test_complex_expressions()
    test_error_handling()
    test_user_example()

    print("\n" + "=" * 60)
    print("[DONE] All extended tests completed!")
    print("=" * 60)
