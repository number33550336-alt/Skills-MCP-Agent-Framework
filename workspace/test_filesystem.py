"""
测试 Filesystem MCP Server
"""

import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))


def main():
    """测试文件系统 MCP"""
    print("=" * 60)
    print("测试 Filesystem MCP Server")
    print("=" * 60)

    try:
        from agent.tools.mcp_manager import MCPManager

        # 初始化管理器（会自动扫描和连接）
        print("\n🔍 正在扫描和连接 MCP servers...")
        manager = MCPManager()

        # 查看状态
        status = manager.get_server_status()
        print(f"\n📊 连接状态:")
        print(f"   总数: {status['total']}")
        print(f"   成功: {status['connected']}")
        print(f"   失败: {status['failed']}")

        # 检查是否有 filesystem server
        if 'filesystem' in status['servers']:
            fs_status = status['servers']['filesystem']['status']
            print(f"\n✅ Filesystem server: {fs_status}")
        else:
            print("\n⚠️  未发现 filesystem server")
            return False

        # 获取所有工具
        tools = manager.get_all_tools()
        print(f"\n🔧 可用工具总数: {len(tools)}")

        # 显示文件系统相关的工具
        print("\n📁 文件系统工具:")
        fs_tools = [t for t in tools if 'file' in t['function']['name'].lower()]

        if fs_tools:
            for tool in fs_tools:
                name = tool['function']['name']
                desc = tool['function']['description']
                print(f"   ✓ {name}")
                print(f"     {desc[:70]}...")
        else:
            print("   ⚠️  未找到文件系统工具")

        print("\n" + "=" * 60)
        print("✅ 测试完成！")
        print("=" * 60)

        return True

    except ImportError as e:
        print(f"\n❌ 导入失败: {e}")
        print("\n💡 请先安装依赖:")
        print("   pip install mcp-use")
        return False

    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
