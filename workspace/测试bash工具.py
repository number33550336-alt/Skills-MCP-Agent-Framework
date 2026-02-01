"""
测试 Bash Tool - 像 Claude Code 一样执行命令
"""

import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from agent.tools.bash_tool import BashTool


def main():
    print("=" * 70)
    print("🖥️  Bash Tool 测试（Windows 兼容）")
    print("=" * 70)

    # 1. 初始化 Bash Tool
    print("\n📦 步骤 1: 初始化 Bash Tool")
    bash = BashTool()

    # 2. 查看工具定义
    print("\n📦 步骤 2: 工具定义")
    tool_def = bash.get_tool_definition()
    print(f"   工具名: {tool_def['function']['name']}")
    print(f"   描述: {tool_def['function']['description']}")

    # 3. 测试简单命令
    print("\n📦 步骤 3: 测试命令")

    test_cases = [
        {
            "name": "查看当前目录",
            "command": "pwd" if bash.shell != "cmd" else "cd"
        },
        {
            "name": "列出文件",
            "command": "ls -la" if bash.shell != "cmd" else "dir"
        },
        {
            "name": "Echo 测试",
            "command": "echo 'Hello from Bash!'"
        },
        {
            "name": "Python 版本",
            "command": "python --version"
        }
    ]

    for test in test_cases:
        print(f"\n🧪 测试: {test['name']}")
        print(f"   命令: {test['command']}")

        result = bash.execute(test['command'])

        if result.get("success"):
            print(f"   ✅ 成功")
            stdout = result['stdout'].strip()
            if stdout:
                # 只显示前3行
                lines = stdout.split('\n')[:3]
                for line in lines:
                    print(f"      {line}")
                if len(stdout.split('\n')) > 3:
                    print(f"      ... (还有 {len(stdout.split('\n')) - 3} 行)")
        else:
            print(f"   ❌ 失败")
            if "error" in result:
                print(f"   错误: {result['error']}")
            if result.get("stderr"):
                print(f"   stderr: {result['stderr'][:100]}")

    # 4. 测试与 LLM 集成
    print("\n" + "=" * 70)
    print("📦 步骤 4: LLM 集成示例")
    print("=" * 70)

    print("\n💡 如何在 Agent 中使用:")
    print("""
from agent.tools.bash_tool import BashTool

# 1. 初始化
bash = BashTool()

# 2. 获取工具定义（传给 LLM）
tools = [bash.get_tool_definition()]

# 3. LLM 调用工具时执行
result = bash.execute("ls -la")

# 4. 返回结果给 LLM
print(result['stdout'])
""")

    print("\n" + "=" * 70)
    print("✅ 测试完成！")
    print("=" * 70)

    print(f"\n🎯 你的系统:")
    print(f"   Shell: {bash.shell}")
    print(f"   超时: {bash.timeout}秒")

    return True


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
