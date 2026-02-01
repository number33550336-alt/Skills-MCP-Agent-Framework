"""
测试 MCP 连接和 API 调用
"""

import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

print("=" * 70)
print("测试 MCP 连接")
print("=" * 70)

try:
    from agent.tools.mcp_manager import MCPManager

    # 1. 初始化
    print("\n✅ 步骤 1: 初始化 MCP Manager")
    manager = MCPManager()

    # 2. 查看状态
    print("\n✅ 步骤 2: 查看连接状态")
    status = manager.get_server_status()
    print(f"   已连接: {status['connected']}/{status['total']}")

    # 3. 获取工具列表
    print("\n✅ 步骤 3: 获取工具列表")
    tools = manager.get_all_tools()

    if tools:
        print(f"\n🔧 找到 {len(tools)} 个工具:")
        for i, tool in enumerate(tools[:5], 1):
            if isinstance(tool, dict):
                # OpenAI format
                name = tool.get('function', {}).get('name', str(tool))
            else:
                name = str(tool)
            print(f"   {i}. {name}")

        if len(tools) > 5:
            print(f"   ... 还有 {len(tools) - 5} 个")

        # 4. 尝试调用一个工具
        print("\n✅ 步骤 4: 测试工具调用")

        # 找到 list_directory 工具
        list_tool = None
        for tool in tools:
            if isinstance(tool, dict):
                name = tool.get('function', {}).get('name', '')
            else:
                name = str(tool)

            if 'list' in name.lower() and 'directory' in name.lower():
                list_tool = name
                break

        if list_tool:
            print(f"   调用工具: {list_tool}")
            result = manager.call_tool(list_tool, {"path": "."})

            print(f"\n📋 结果:")
            if isinstance(result, dict):
                print(f"   类型: {type(result)}")
                print(f"   键: {list(result.keys())}")
                if 'error' in result:
                    print(f"   错误: {result['error']}")
                else:
                    print(f"   成功!")
            else:
                print(f"   {str(result)[:200]}")
        else:
            print("   ⚠️  未找到 list_directory 工具")

    else:
        print("❌ 未获取到任何工具")

    print("\n" + "=" * 70)
    print("✅ 测试完成")
    print("=" * 70)

except ImportError as e:
    print(f"\n❌ 导入失败: {e}")
    print("\n💡 请安装依赖:")
    print("   pip install mcp-use")

except Exception as e:
    print(f"\n❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()
