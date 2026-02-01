"""测试工具加载器"""
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

print("=" * 70)
print("Testing Tool Loader with MCP HTTP Support")
print("=" * 70)

try:
    from agent.core.tool_loader import ToolLoader

    loader = ToolLoader()
    tools = loader.load_all()

    print("\n" + "=" * 70)
    print("Tool Loading Summary")
    print("=" * 70)

    # 分类工具
    mcp_tools = [t for t in tools if t['function']['name'].startswith('mcp__')]
    skill_tools = [t for t in tools if t['function']['name'].startswith('skill__')]
    builtin_tools = [t for t in tools if not t['function']['name'].startswith(('mcp__', 'skill__'))]

    print(f"\nTotal tools loaded: {len(tools)}")
    print(f"  - MCP tools: {len(mcp_tools)}")
    print(f"  - Skills: {len(skill_tools)}")
    print(f"  - Builtin tools: {len(builtin_tools)}")

    if mcp_tools:
        print(f"\n{'-' * 70}")
        print(f"MCP Tools (first 5):")
        print(f"{'-' * 70}")
        for tool in mcp_tools[:5]:
            name = tool['function']['name']
            desc = tool['function'].get('description', 'No description')[:60]
            print(f"  - {name}")
            print(f"    {desc}...")
        if len(mcp_tools) > 5:
            print(f"  ... and {len(mcp_tools) - 5} more")

    print("\n" + "=" * 70)
    print("SUCCESS - All tools loaded!")
    print("=" * 70)

except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()
    print("\n" + "=" * 70)
    print("FAILED - Tool loading failed!")
    print("=" * 70)
