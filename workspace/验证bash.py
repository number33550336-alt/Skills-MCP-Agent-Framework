"""
验证 Bash 检测和使用
"""

import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from agent.tools.bash_tool import BashTool


def main():
    print("=" * 70)
    print("🔍 Bash 检测验证")
    print("=" * 70)

    # 初始化
    bash = BashTool()

    print(f"\n✅ 检测结果:")
    print(f"   Shell: {bash.shell}")
    print(f"   类型: {'Git Bash' if 'Program Files' in bash.shell else 'Other'}")

    # 测试 bash 特有命令
    print("\n🧪 测试 Bash 命令:")

    tests = [
        {
            "name": "which bash",
            "cmd": "which bash",
            "desc": "查找 bash 位置"
        },
        {
            "name": "ls -la",
            "cmd": "ls -la | head -5",
            "desc": "列出文件（Unix 风格）"
        },
        {
            "name": "pwd",
            "cmd": "pwd",
            "desc": "显示当前目录（Unix 风格）"
        },
        {
            "name": "echo $SHELL",
            "cmd": "echo $SHELL",
            "desc": "显示当前 shell"
        }
    ]

    for test in tests:
        print(f"\n📝 {test['name']} - {test['desc']}")
        result = bash.execute(test['cmd'])

        if result.get('success'):
            print(f"   ✅ 成功")
            stdout = result['stdout'].strip()
            if stdout:
                # 只显示前3行
                lines = stdout.split('\n')[:3]
                for line in lines:
                    print(f"      {line}")
        else:
            print(f"   ❌ 失败: {result.get('error', 'Unknown')}")
            if result.get('stderr'):
                print(f"   stderr: {result['stderr'][:100]}")

    print("\n" + "=" * 70)
    print("📊 总结")
    print("=" * 70)

    if "Program Files" in bash.shell or bash.shell == "bash":
        print("✅ 已使用 Git Bash")
        print("   你现在可以使用 Unix 风格的命令：")
        print("   - ls, pwd, grep, sed, awk...")
        print("   - 管道: command1 | command2")
        print("   - 环境变量: $HOME, $PATH...")
    elif bash.shell == "wsl":
        print("✅ 已使用 WSL")
        print("   完整的 Linux 环境可用")
    else:
        print("⚠️  当前使用 CMD")
        print("   只能使用 Windows 命令：dir, cd, type...")
        print("\n💡 建议:")
        print("   1. 安装 Git for Windows 获得 Bash")
        print("   2. 或启用 WSL")

    return True


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
