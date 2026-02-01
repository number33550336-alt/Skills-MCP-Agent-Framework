"""
测试 Calculator Skill
演示如何使用 calculator skill 进行算术运算
"""

import sys
from pathlib import Path

# 添加 calculator/scripts 到路径
sys.path.insert(0, str(Path(__file__).parent / "calculator" / "scripts"))

from calculate import calculate


def test_calculator():
    """测试计算器功能"""
    print("=" * 60)
    print("Calculator Skill Test")
    print("=" * 60)

    test_cases = [
        ("12 * 122", 1464),
        ("100 / 4", 25),
        ("2 ** 10", 1024),
        ("(10 + 5) * 2", 30),
        ("100 % 7", 2),
        ("50 - 25", 25),
        ("10 + 20 + 30", 60),
    ]

    print("\n运行测试用例:\n")

    for expression, expected in test_cases:
        try:
            result = calculate(expression)
            status = "[PASS]" if result == expected else "[FAIL]"
            print(f"{status} {expression:20s} = {result:5} (expected: {expected})")
        except Exception as e:
            print(f"[FAIL] {expression:20s} = Error: {e}")

    print("\n" + "=" * 60)
    print("[DONE] All tests completed!")
    print("=" * 60)


if __name__ == "__main__":
    test_calculator()
