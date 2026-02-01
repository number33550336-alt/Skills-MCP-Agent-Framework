"""
完整 Agent 演示：MCP + Bash Tool

展示如何像 Claude Code 一样同时使用：
- MCP 工具（文件操作）
- Bash Tool（命令执行）
"""

import sys
import json
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


def demo_with_bash_only():
    """演示 1: 只使用 Bash Tool"""
    print("=" * 70)
    print("演示 1: 使用 Bash Tool（不依赖 MCP）")
    print("=" * 70)

    from agent.tools.bash_tool import BashTool
    from agent.core.llm import LLMClient

    # 初始化
    bash = BashTool()
    llm = LLMClient()

    # 获取工具定义
    tools = [bash.get_tool_definition()]

    print(f"\n✅ 已加载 {len(tools)} 个工具:")
    print(f"   - {tools[0]['function']['name']}: {tools[0]['function']['description'][:50]}...")

    # 构建消息
    task = "列出当前目录的所有 Python 文件"
    messages = [
        {"role": "system", "content": "你是智能助手，可以使用 bash 命令。"},
        {"role": "user", "content": task}
    ]

    print(f"\n🎯 任务: {task}")
    print("\n💭 LLM 思考中...")

    try:
        # LLM 调用
        response = llm.generate_with_tools(messages, tools)
        message = response.choices[0].message

        # 检查工具调用
        if message.tool_calls:
            for tc in message.tool_calls:
                args = json.loads(tc.function.arguments)
                command = args.get('command', '')

                print(f"\n🔧 LLM 决定执行命令:")
                print(f"   {command}")

                # 执行 bash
                result = bash.execute(command)

                print(f"\n📋 执行结果:")
                if result.get("success"):
                    print(f"   ✅ 成功")
                    print(f"   输出:\n{result['stdout'][:300]}")
                else:
                    print(f"   ❌ 失败: {result.get('error', 'Unknown error')}")

        else:
            print(f"\n📝 LLM 直接回答:")
            print(message.content)

    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()


def demo_with_mcp_and_bash():
    """演示 2: 同时使用 MCP 和 Bash（如果 MCP 可用）"""
    print("\n\n" + "=" * 70)
    print("演示 2: 同时使用 MCP + Bash Tool")
    print("=" * 70)

    from agent.tools.bash_tool import BashTool

    # 初始化 Bash
    bash = BashTool()
    tools = [bash.get_tool_definition()]

    # 尝试加载 MCP
    try:
        from agent.tools.mcp_manager import MCPManager
        manager = MCPManager()
        mcp_tools = manager.get_all_tools()

        if mcp_tools:
            tools.extend(mcp_tools)
            print(f"\n✅ 已加载工具:")
            print(f"   - Bash Tool: 1 个")
            print(f"   - MCP Tools: {len(mcp_tools)} 个")
        else:
            print(f"\n⚠️  MCP 未连接，仅使用 Bash Tool")

    except Exception as e:
        print(f"\n⚠️  MCP 加载失败: {e}")
        print("   继续使用 Bash Tool")

    print(f"\n📊 总工具数: {len(tools)}")

    # 这里可以继续实现 LLM 调用逻辑
    print("\n💡 Agent 现在拥有:")
    print("   ✅ 文件操作能力（MCP 或 Bash）")
    print("   ✅ 命令执行能力（Bash）")
    print("   ✅ 可以像 Claude Code 一样工作！")


def main():
    print("\n🤖 完整 Agent 演示\n")

    # 演示 1: 只用 Bash
    demo_with_bash_only()

    # 演示 2: Bash + MCP
    demo_with_mcp_and_bash()

    print("\n\n" + "=" * 70)
    print("✅ 演示完成！")
    print("=" * 70)

    print("\n📖 总结:")
    print("   1. Bash Tool 是内置工具，直接可用")
    print("   2. MCP 是外部服务，需要配置")
    print("   3. 两者可以同时使用，互补")
    print("   4. Claude Code 也是这样设计的！")

    print("\n🚀 下一步:")
    print("   - 运行: python workspace/测试bash工具.py")
    print("   - 然后可以在 Agent 中同时使用 MCP 和 Bash")


if __name__ == "__main__":
    main()
