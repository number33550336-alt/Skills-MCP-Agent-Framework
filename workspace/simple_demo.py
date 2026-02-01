"""
超简单演示：给任务 → 调用 MCP → 返回结果

就这么简单！
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# 验证
if not (project_root / 'agent').exists():
    raise RuntimeError(f"找不到 agent 目录")

from agent.tools.mcp_manager import MCPManager
from agent.core.llm import LLMClient
import json


def run_agent(task: str):
    """
    运行 Agent：给任务，返回结果

    就这么简单：
    1. 初始化 Manager 和 LLM
    2. 获取工具列表
    3. LLM 调用工具
    4. 返回结果
    """

    # 1. 初始化
    manager = MCPManager()
    llm = LLMClient()
    tools = manager.get_all_tools()

    # 2. 构建消息
    messages = [
        {"role": "system", "content": "你是智能助手，可以使用工具完成任务。"},
        {"role": "user", "content": task}
    ]

    # 3. LLM 调用（自动使用工具）
    response = llm.generate_with_tools(messages, tools=tools)

    # 4. 处理结果
    message = response.choices[0].message

    # 如果调用了工具
    if message.tool_calls:
        for tool_call in message.tool_calls:
            # 执行工具
            result = manager.call_tool(
                tool_call.function.name,
                json.loads(tool_call.function.arguments)
            )

            # 将结果添加到对话
            messages.append({
                "role": "assistant",
                "content": None,
                "tool_calls": [tool_call]
            })
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })

        # 让 LLM 总结结果
        final_response = llm.generate_with_tools(messages, tools=tools)
        return final_response.choices[0].message.content

    # 如果没调用工具，直接返回
    return message.content


if __name__ == "__main__":
    # 使用示例
    print("🤖 简单 Agent 演示\n")

    task = "列出当前项目的目录和文件"
    print(f"任务: {task}\n")

    result = run_agent(task)

    print("结果:")
    print("-" * 60)
    print(result)
    print("-" * 60)
