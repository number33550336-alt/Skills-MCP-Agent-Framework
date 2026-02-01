"""
最简演示：一个函数搞定

用法：
    result = agent("列出项目文件")
    print(result)
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# 验证路径
if not (project_root / 'agent').exists():
    raise RuntimeError(f"找不到 agent 目录，当前路径: {project_root}")


def agent(task: str) -> str:
    """
    给任务，返回结果

    Args:
        task: 用户任务

    Returns:
        执行结果
    """
    from agent.tools.mcp_manager import MCPManager
    from agent.core.llm import LLMClient
    import json

    # 初始化
    manager = MCPManager()
    llm = LLMClient()
    tools = manager.get_all_tools()

    # 第一次调用：LLM 决定使用什么工具
    messages = [
        {"role": "system", "content": "你是智能助手，可以使用工具。"},
        {"role": "user", "content": task}
    ]

    response = llm.generate_with_tools(messages, tools)
    message = response.choices[0].message

    # 如果 LLM 调用了工具
    if message.tool_calls:
        # 执行工具
        for tc in message.tool_calls:
            result = manager.call_tool(
                tc.function.name,
                json.loads(tc.function.arguments)
            )

            # 添加到对话
            messages.append({"role": "assistant", "content": None, "tool_calls": [tc]})
            messages.append({"role": "tool", "tool_call_id": tc.id, "content": json.dumps(result)})

        # 第二次调用：让 LLM 总结结果
        response = llm.generate_with_tools(messages, tools)
        return response.choices[0].message.content

    # 没调用工具，直接返回
    return message.content


# ============================================
# 使用示例
# ============================================

if __name__ == "__main__":
    # 示例 1：列出文件
    print("示例 1: 列出项目文件")
    print("=" * 60)
    result = agent("列出当前项目的目录和主要文件")
    print(result)

    print("\n\n示例 2: 读取文件")
    print("=" * 60)
    result = agent("读取 README.md 的前100个字符")
    print(result)
