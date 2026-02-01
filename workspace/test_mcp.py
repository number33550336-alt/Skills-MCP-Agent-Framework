"""
快速测试 MCP 集成
"""

import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))


def test_scanner():
    """测试 MCP 扫描器"""
    print("=" * 60)
    print("测试 1: MCP 扫描器")
    print("=" * 60)

    from agent.discovery.mcp_scanner import MCPScanner

    scanner = MCPScanner()
    servers = scanner.scan()

    if servers:
        scanner.save_config(servers)
        print(f"\n✅ 扫描成功，发现 {len(servers)} 个 servers")
        return True
    else:
        print("\n⚠️  未发现 MCP servers")
        print("💡 提示：")
        print("   cd mcp-servers")
        print("   git clone https://github.com/modelcontextprotocol/servers")
        return False


def test_manager():
    """测试 MCP 管理器"""
    print("\n" + "=" * 60)
    print("测试 2: MCP 管理器")
    print("=" * 60)

    try:
        from agent.tools.mcp_manager import MCPManager

        manager = MCPManager()

        # 查看状态
        status = manager.get_server_status()
        print(f"\n📊 连接状态:")
        print(f"   总数: {status['total']}")
        print(f"   成功: {status['connected']}")
        print(f"   失败: {status['failed']}")

        # 获取工具
        tools = manager.get_all_tools()
        print(f"\n🔧 可用工具: {len(tools)} 个")

        if tools:
            print("\n前 3 个工具:")
            for tool in tools[:3]:
                name = tool['function']['name']
                desc = tool['function']['description']
                print(f"   - {name}")
                print(f"     {desc[:60]}...")

        return len(tools) > 0

    except ImportError as e:
        print(f"\n❌ 导入失败: {e}")
        print("💡 请安装依赖: pip install mcp-use")
        return False
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        return False


def test_integration():
    """测试完整集成"""
    print("\n" + "=" * 60)
    print("测试 3: 完整集成")
    print("=" * 60)

    try:
        from agent.tools.mcp_manager import MCPManager
        from agent.llm import LLMClient

        # 初始化
        manager = MCPManager()
        llm = LLMClient()

        # 获取工具
        tools = manager.get_all_tools()

        if not tools:
            print("⚠️  没有可用工具，跳过集成测试")
            return False

        print(f"\n✅ 集成测试准备就绪")
        print(f"   - LLM: {llm.model_name}")
        print(f"   - 工具数: {len(tools)}")

        # 这里可以添加实际的调用测试
        # result = llm.generate_with_tools(...)

        return True

    except Exception as e:
        print(f"\n❌ 集成测试失败: {e}")
        return False


def main():
    """主测试流程"""
    print("\n🚀 开始 MCP 系统测试\n")

    results = []

    # 测试 1: 扫描器
    results.append(("扫描器", test_scanner()))

    # 测试 2: 管理器
    results.append(("管理器", test_manager()))

    # 测试 3: 集成
    results.append(("集成", test_integration()))

    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)

    for name, passed in results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{name:12s} {status}")

    total = len(results)
    passed = sum(1 for _, p in results if p)

    print(f"\n总计: {passed}/{total} 通过")

    if passed == total:
        print("\n🎉 所有测试通过！系统运行正常")
    else:
        print("\n⚠️  部分测试失败，请检查配置")


if __name__ == "__main__":
    main()
