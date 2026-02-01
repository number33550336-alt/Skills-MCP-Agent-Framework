"""
测试权限请求的 [E] 额外指令功能

演示：
1. Agent 尝试执行需要权限的操作
2. 用户选择 [E] 添加额外指令
3. AI 基于额外指令重新思考
"""

import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from agent.core.main import Agent


def test_extra_instruction():
    """测试额外指令功能"""
    print("=" * 70)
    print("测试权限请求 [E] 额外指令功能")
    print("=" * 70)

    # 创建 Agent
    agent = Agent()

    # 设置权限模式为 ask
    agent.tool_loader.permission_manager.set_mode("ask")

    print("\n💡 测试场景:")
    print("   任务: 创建一个测试文件")
    print("   当权限请求出现时, 请选择 [E] 并输入额外指令")
    print("   例如: '文件名改为 demo.txt' 或 '添加一些示例内容'\n")

    # 任务
    task = "在 workspace/temp/ 目录下创建一个测试文件 test.txt，内容是 hello world"

    print(f"📝 用户任务: {task}\n")

    # 运行 Agent
    try:
        response = agent.run(task)
        print(f"\n🤖 Agent 最终响应: {response}\n")

    except KeyboardInterrupt:
        print("\n\n👋 用户中断")

    print("=" * 70)
    print("测试完成")
    print("=" * 70)


def test_interactive_mode():
    """交互模式测试"""
    print("=" * 70)
    print("交互模式 - 测试额外指令功能")
    print("=" * 70)

    agent = Agent()
    agent.tool_loader.permission_manager.set_mode("ask")

    print("\n💡 使用说明:")
    print("   1. 输入需要权限的任务（例如: 写文件、删除文件）")
    print("   2. 当权限请求出现时，选择 [E]")
    print("   3. 输入额外指令，AI 会重新思考")
    print("   4. 输入 'quit' 退出\n")

    while True:
        try:
            user_input = input("👤 你: ").strip()

            if not user_input:
                continue

            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n👋 再见！")
                break

            print()
            response = agent.run(user_input)
            print(f"\n🤖 Agent: {response}\n")

        except KeyboardInterrupt:
            print("\n\n👋 检测到 Ctrl+C，退出...")
            break
        except Exception as e:
            print(f"\n❌ 错误: {e}\n")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "interactive":
        test_interactive_mode()
    else:
        test_extra_instruction()
