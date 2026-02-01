"""
测试完整 Agent - 自动加载工具 + 多轮对话
"""

import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


def test_tool_loader():
    """测试工具加载器"""
    print("=" * 70)
    print("📦 测试 1: 工具加载器")
    print("=" * 70)

    from agent.core.tool_loader import ToolLoader

    loader = ToolLoader()
    tools = loader.load_all()

    print("\n✅ 测试完成！")
    print(f"   总工具数: {len(tools)}")

    return len(tools) > 0


def test_agent_simple():
    """测试 Agent 简单任务"""
    print("\n\n" + "=" * 70)
    print("🤖 测试 2: Agent 简单任务")
    print("=" * 70)

    from agent.core.main import Agent

    agent = Agent()

    # 简单任务
    task = "用 bash 命令列出当前目录"

    print(f"\n📝 任务: {task}")
    print("\n" + "-" * 70)

    try:
        response = agent.run(task)

        print("\n" + "-" * 70)
        print(f"\n🤖 响应:\n{response}")

        return True

    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_agent_context():
    """测试 Agent 上下文管理"""
    print("\n\n" + "=" * 70)
    print("📋 测试 3: 上下文管理 (JSON)")
    print("=" * 70)

    from agent.core.main import Agent

    agent = Agent()

    # 运行任务
    agent.run("echo 'Hello'")

    # 查看上下文
    context_json = agent.get_context_json()

    print("\n✅ 上下文 JSON:")
    print(context_json[:500])
    print("...")

    # 保存上下文
    context_file = project_root / "workspace" / "temp" / "agent_context.json"
    context_file.parent.mkdir(exist_ok=True)

    agent.save_context(str(context_file))

    return True


def main():
    """主测试流程"""
    print("\n🧪 完整 Agent 测试套件\n")

    results = []

    # 测试 1: 工具加载
    results.append(("工具加载器", test_tool_loader()))

    # 测试 2: 简单任务
    results.append(("Agent 简单任务", test_agent_simple()))

    # 测试 3: 上下文管理
    results.append(("上下文管理", test_agent_context()))

    # 总结
    print("\n\n" + "=" * 70)
    print("📊 测试总结")
    print("=" * 70)

    for name, passed in results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{name:20s} {status}")

    total = len(results)
    passed = sum(1 for _, p in results if p)

    print(f"\n总计: {passed}/{total} 通过")

    if passed == total:
        print("\n🎉 所有测试通过！Agent 系统运行正常")
    else:
        print("\n⚠️  部分测试失败")

    # 使用说明
    print("\n" + "=" * 70)
    print("📖 使用说明")
    print("=" * 70)
    print("\n运行完整 Agent:")
    print("  python agent/core/main.py              # 简单演示")
    print("  python agent/core/main.py interactive  # 交互模式")

    print("\n单独测试工具加载:")
    print("  python agent/core/tool_loader.py")

    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
