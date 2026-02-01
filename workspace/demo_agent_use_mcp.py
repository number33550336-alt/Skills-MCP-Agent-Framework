"""
演示：Agent 使用 MCP 工具
展示如何让 LLM Agent 调用 MCP 工具来遍历项目
"""

import sys
import json
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))


def demo_simple_call():
    """演示 1: 简单调用 MCP 工具"""
    print("=" * 70)
    print("演示 1: 直接调用 MCP 工具")
    print("=" * 70)

    from agent.tools.mcp_manager import MCPManager

    # 初始化
    manager = MCPManager()

    # 获取工具列表
    tools = manager.get_all_tools()
    print(f"\n✅ 已加载 {len(tools)} 个工具")

    # 找到 list_directory 工具
    list_tool = None
    for tool in tools:
        name = tool['function']['name']
        if 'list' in name.lower() and 'directory' in name.lower():
            list_tool = name
            print(f"\n🔧 找到工具: {list_tool}")
            break

    if not list_tool:
        print("❌ 未找到 list_directory 工具")
        return

    # 调用工具
    print(f"\n📂 列出项目根目录...")
    result = manager.call_tool(list_tool, {"path": "."})

    # 显示结果
    print("\n📋 结果:")
    print(json.dumps(result, indent=2, ensure_ascii=False))


def demo_with_llm():
    """演示 2: 让 LLM 使用 MCP 工具"""
    print("\n\n" + "=" * 70)
    print("演示 2: LLM Agent 使用 MCP 工具")
    print("=" * 70)

    from agent.tools.mcp_manager import MCPManager
    from agent.llm import LLMClient

    # 初始化
    manager = MCPManager()
    llm = LLMClient()

    # 获取所有工具
    tools = manager.get_all_tools()
    print(f"\n✅ 已加载 {len(tools)} 个工具")

    # 构建提示
    print("\n🤖 构建 LLM 提示...")

    # 用户任务
    user_task = "请列出当前项目的目录结构，告诉我有哪些文件夹和文件"

    # 系统提示
    system_prompt = f"""你是一个智能助手，可以使用工具来完成任务。

可用工具:
{json.dumps([{
    'name': t['function']['name'],
    'description': t['function']['description'],
    'parameters': t['function']['parameters']
} for t in tools], indent=2, ensure_ascii=False)}

请分析用户任务，决定使用哪个工具，并给出调用参数。

输出格式（JSON）:
{{
    "tool_name": "工具名称",
    "arguments": {{"参数名": "参数值"}},
    "reasoning": "为什么选择这个工具"
}}
"""

    # 调用 LLM
    print("\n💭 LLM 思考中...")

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_task}
    ]

    # 注意：你的 LLMClient 目前只有 generate() 方法
    # 我们需要先用简单的方式调用
    prompt = f"{system_prompt}\n\n用户任务: {user_task}"

    try:
        response = llm.generate(prompt, max_tokens=500)
        print(f"\n🤖 LLM 响应:")
        print("-" * 70)
        print(response)
        print("-" * 70)

        # 尝试解析 JSON 响应
        try:
            # 提取 JSON（可能包含在其他文本中）
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                decision = json.loads(json_match.group())

                tool_name = decision.get('tool_name')
                arguments = decision.get('arguments', {})
                reasoning = decision.get('reasoning', '')

                print(f"\n📊 解析结果:")
                print(f"   工具: {tool_name}")
                print(f"   参数: {arguments}")
                print(f"   理由: {reasoning}")

                # 执行工具
                if tool_name:
                    print(f"\n⚙️  执行工具: {tool_name}")
                    result = manager.call_tool(tool_name, arguments)

                    print(f"\n✅ 工具执行结果:")
                    print(json.dumps(result, indent=2, ensure_ascii=False)[:500])

            else:
                print("\n⚠️  未找到 JSON 响应，LLM 可能直接回答了问题")

        except json.JSONDecodeError:
            print("\n⚠️  LLM 响应不是有效的 JSON，这是因为模型可能直接回答了问题")
            print("💡 提示: 需要微调提示词，让 LLM 输出标准 JSON 格式")

    except Exception as e:
        print(f"\n❌ LLM 调用失败: {e}")


def demo_agent_loop():
    """演示 3: 简单的 Agent Loop"""
    print("\n\n" + "=" * 70)
    print("演示 3: 简单的 Agent Loop（ReAct 模式）")
    print("=" * 70)

    from agent.tools.mcp_manager import MCPManager

    manager = MCPManager()
    tools = manager.get_all_tools()

    print("\n📋 模拟 Agent 循环:")
    print("-" * 70)

    # 模拟 Agent 的思考-行动-观察循环
    steps = [
        {
            "thought": "用户想查看项目结构，我需要先列出根目录",
            "action": "mcp__filesystem__list_directory",
            "action_input": {"path": "."}
        },
        {
            "thought": "我看到了 agent、skills、workspace 等目录，让我查看 skills 目录的内容",
            "action": "mcp__filesystem__list_directory",
            "action_input": {"path": "skills"}
        }
    ]

    for i, step in enumerate(steps, 1):
        print(f"\n🔄 步骤 {i}:")
        print(f"   💭 Thought: {step['thought']}")
        print(f"   🎯 Action: {step['action']}")
        print(f"   📝 Input: {step['action_input']}")

        # 执行工具
        result = manager.call_tool(step['action'], step['action_input'])

        print(f"   👀 Observation:")
        # 简化输出
        if isinstance(result, dict):
            if 'content' in result:
                print(f"      {str(result['content'])[:200]}...")
            else:
                print(f"      {str(result)[:200]}...")

    print("\n✅ Agent Loop 完成!")


def main():
    """主函数"""

    print("\n" + "=" * 70)
    print("🤖 Agent 使用 MCP 工具演示")
    print("=" * 70)

    try:
        # 演示 1: 直接调用
        demo_simple_call()

        # 演示 2: LLM 使用工具
        demo_with_llm()

        # 演示 3: Agent Loop
        demo_agent_loop()

        print("\n\n" + "=" * 70)
        print("✅ 所有演示完成！")
        print("=" * 70)

        print("\n💡 关键要点:")
        print("1. MCP Manager 提供了统一的工具接口")
        print("2. LLM 可以通过 function calling 调用这些工具")
        print("3. Agent Loop 通过 思考-行动-观察 循环完成复杂任务")

        return True

    except ImportError as e:
        print(f"\n❌ 导入失败: {e}")
        print("💡 请先安装: pip install mcp-use")
        return False

    except Exception as e:
        print(f"\n❌ 执行失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
