"""
完整演示：Agent 使用 LLM + MCP 遍历项目（零配置）

特点：
- ✅ 新增 MCP server 自动可用
- ✅ 无需修改代码或配置
- ✅ 动态获取所有工具
"""

import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent))

import json


def main():
    print("=" * 80)
    print("🤖 Agent 零配置使用 MCP 工具遍历项目")
    print("=" * 80)

    try:
        from agent.tools.mcp_manager import MCPManager
        from agent.core.llm import LLMClient

        # ============================================
        # 步骤 1: 初始化（自动发现所有 MCP servers）
        # ============================================
        print("\n📦 步骤 1: 初始化 (零配置自动发现)")
        print("-" * 80)

        manager = MCPManager()  # ✅ 自动扫描 mcp-servers/ 目录
        llm = LLMClient()

        status = manager.get_server_status()
        print(f"✅ 自动发现并连接 {status['connected']} 个 MCP servers")
        print(f"   模型: {llm.model_name}")

        # ============================================
        # 步骤 2: 动态获取所有工具（无需配置）
        # ============================================
        print("\n📦 步骤 2: 动态获取工具列表")
        print("-" * 80)

        tools = manager.get_all_tools()  # ✅ 动态获取，新增 MCP 自动包含
        print(f"✅ 动态加载 {len(tools)} 个工具")

        print("\n🔧 可用工具:")
        for i, tool in enumerate(tools[:5], 1):
            name = tool['function']['name']
            desc = tool['function']['description'][:50]
            print(f"   {i}. {name}")
            print(f"      {desc}...")

        if len(tools) > 5:
            print(f"   ... 还有 {len(tools) - 5} 个工具")

        # ============================================
        # 步骤 3: 定义任务
        # ============================================
        print("\n📦 步骤 3: 定义任务")
        print("-" * 80)

        user_task = "遍历当前项目，列出所有目录和主要文件"
        print(f"🎯 用户任务: {user_task}")

        # ============================================
        # 步骤 4: LLM 使用工具（支持 function calling）
        # ============================================
        print("\n📦 步骤 4: LLM 调用工具")
        print("-" * 80)

        # 构建消息
        messages = [
            {
                "role": "system",
                "content": """你是一个智能助手，可以使用工具完成任务。
当需要列出目录时，使用 list_directory 工具。
分析任务，选择合适的工具并给出参数。"""
            },
            {
                "role": "user",
                "content": user_task
            }
        ]

        print("💭 调用 LLM (with tools)...")

        # ✅ 关键：动态传入 tools，新增 MCP server 自动可用
        response = llm.generate_with_tools(
            messages=messages,
            tools=tools  # 动态获取的工具列表
        )

        # ============================================
        # 步骤 5: 处理 LLM 响应
        # ============================================
        print("\n📦 步骤 5: 处理响应")
        print("-" * 80)

        message = response.choices[0].message

        # 检查是否有工具调用
        if message.tool_calls:
            print(f"✅ LLM 决定使用工具")

            for tool_call in message.tool_calls:
                tool_name = tool_call.function.name
                tool_args = json.loads(tool_call.function.arguments)

                print(f"\n🔧 工具调用:")
                print(f"   名称: {tool_name}")
                print(f"   参数: {tool_args}")

                # ============================================
                # 步骤 6: 执行工具
                # ============================================
                print(f"\n⚙️  执行工具...")

                result = manager.call_tool(tool_name, tool_args)

                print(f"✅ 工具执行完成")

                # ============================================
                # 步骤 7: 展示结果
                # ============================================
                print("\n📋 结果:")
                print("-" * 80)

                # 解析结果
                if isinstance(result, dict):
                    if 'content' in result:
                        content = result['content']
                        if isinstance(content, list) and len(content) > 0:
                            text = content[0].get('text', '')

                            # 尝试解析为 JSON
                            try:
                                entries = json.loads(text)
                                if isinstance(entries, list):
                                    print(f"📁 发现 {len(entries)} 个项目:\n")

                                    dirs = []
                                    files = []

                                    for entry in entries:
                                        if isinstance(entry, dict):
                                            name = entry.get('name', str(entry))
                                            is_dir = entry.get('type') == 'directory'
                                        else:
                                            name = str(entry)
                                            is_dir = '.' not in name

                                        if is_dir:
                                            dirs.append(name)
                                        else:
                                            files.append(name)

                                    # 显示目录
                                    if dirs:
                                        print("📂 目录:")
                                        for d in sorted(dirs):
                                            print(f"   📁 {d}/")

                                    # 显示文件
                                    if files:
                                        print("\n📄 文件:")
                                        for f in sorted(files):
                                            icon = {
                                                '.py': '🐍',
                                                '.md': '📖',
                                                '.json': '⚙️',
                                                '.txt': '📝'
                                            }.get(Path(f).suffix, '📄')
                                            print(f"   {icon} {f}")

                                    print(f"\n📊 统计: {len(dirs)} 个目录, {len(files)} 个文件")

                            except json.JSONDecodeError:
                                print(text[:500])

                    else:
                        print(json.dumps(result, indent=2, ensure_ascii=False)[:500])

        else:
            # LLM 直接回答了，没有使用工具
            print(f"📝 LLM 直接回答:")
            print(message.content)

        # ============================================
        # 总结
        # ============================================
        print("\n" + "=" * 80)
        print("✅ 演示完成！")
        print("=" * 80)

        print("\n💡 关键特性:")
        print("   ✅ 零配置 - 无需修改代码")
        print("   ✅ 自动发现 - 新增 MCP server 自动可用")
        print("   ✅ 动态加载 - 工具列表实时获取")
        print("   ✅ Function Calling - LLM 自动选择工具")

        print("\n🚀 如何添加新 MCP server:")
        print("   1. 将 MCP server 放到 mcp-servers/ 目录")
        print("   2. 重启 agent")
        print("   3. 完成！新工具自动可用")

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
    print("\n💡 提示:")
    print("   这个演示展示了如何实现零配置的 MCP 集成")
    print("   新增 MCP server 后，无需修改任何代码即可使用\n")

    success = main()
    sys.exit(0 if success else 1)
