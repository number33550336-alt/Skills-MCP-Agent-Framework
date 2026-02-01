"""
快速测试导入是否正常
"""

import sys
from pathlib import Path

# 添加项目根目录
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

print("=" * 60)
print("测试导入")
print("=" * 60)

print(f"\n项目根目录: {project_root}")
print(f"agent 目录存在: {(project_root / 'agent').exists()}")
print(f"Python 路径: {sys.path[:3]}")

# 测试导入
try:
    from agent.tools.mcp_manager import MCPManager
    print("\n✅ 导入成功: MCPManager")

    from agent.core.llm import LLMClient
    print("✅ 导入成功: LLMClient")

    # 测试初始化
    print("\n尝试初始化...")
    manager = MCPManager()
    print("✅ MCPManager 初始化成功")

    llm = LLMClient()
    print(f"✅ LLMClient 初始化成功 (模型: {llm.model_name})")

    print("\n" + "=" * 60)
    print("✅ 所有测试通过！")
    print("=" * 60)

except ImportError as e:
    print(f"\n❌ 导入失败: {e}")
    print(f"\n调试信息:")
    print(f"  - 当前目录: {Path.cwd()}")
    print(f"  - 脚本位置: {Path(__file__).absolute()}")
    print(f"  - 项目根目录: {project_root.absolute()}")
    print(f"  - agent 存在: {(project_root / 'agent').exists()}")

except Exception as e:
    print(f"\n❌ 错误: {e}")
    import traceback
    traceback.print_exc()
