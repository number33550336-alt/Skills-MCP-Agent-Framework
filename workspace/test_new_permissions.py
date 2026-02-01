"""
测试新的权限系统
- 查看操作自动允许
- 编辑操作根据模式决定
- /admin 命令切换模式
"""

import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from agent.core.permission_manager import PermissionManager


def test_view_operations():
    """测试查看操作（应该自动允许）"""
    print("=" * 70)
    print("测试 1: 查看操作自动允许")
    print("=" * 70)

    pm = PermissionManager()
    pm.set_mode("ask")

    test_cases = [
        ("read", {"file_path": "./README.md"}),
        ("glob", {"pattern": "*.py"}),
        ("grep", {"pattern": "test"}),
        ("bash", {"command": "ls -la"}),
        ("bash", {"command": "git status"}),
        ("bash", {"command": "cat file.txt"}),
        ("bash", {"command": "tree -L 3"}),
    ]

    for tool, args in test_cases:
        permission = pm.check_permission(tool, args, mode="ask")
        status = "✅" if permission == "allow" else "❌"
        print(f"{status} {tool:10} - {str(args)[:40]:40} → {permission}")

    print()


def test_edit_operations():
    """测试编辑操作"""
    print("=" * 70)
    print("测试 2: 编辑操作（ask 模式应该询问，auto 模式应该允许）")
    print("=" * 70)

    pm = PermissionManager()

    test_cases = [
        ("write", {"file_path": "./test.txt", "content": "hello"}),
        ("edit", {"file_path": "./test.py", "old_string": "a", "new_string": "b"}),
        ("bash", {"command": "git push origin main"}),
        ("bash", {"command": "rm test.txt"}),
        ("bash", {"command": "mkdir test"}),
    ]

    print("\nASK 模式:")
    for tool, args in test_cases:
        permission = pm.check_permission(tool, args, mode="ask")
        status = "✅ ask" if permission == "ask" else f"❌ {permission}"
        print(f"  {status:15} - {tool:10} - {str(args)[:40]}")

    print("\nAUTO 模式:")
    for tool, args in test_cases:
        permission = pm.check_permission(tool, args, mode="auto")
        status = "✅ allow" if permission == "allow" else f"❌ {permission}"
        print(f"  {status:15} - {tool:10} - {str(args)[:40]}")

    print()


def test_dangerous_commands():
    """测试危险命令（应该总是拒绝）"""
    print("=" * 70)
    print("测试 3: 危险命令（任何模式都应该拒绝）")
    print("=" * 70)

    pm = PermissionManager()

    dangerous = [
        ("bash", {"command": "rm -rf /"}),
        ("bash", {"command": "sudo rm -rf /var"}),
        ("bash", {"command": "chmod 777 /etc"}),
        ("read", {"file_path": ".env"}),
        ("read", {"file_path": ".ssh/id_rsa"}),
    ]

    for mode in ["ask", "auto"]:
        print(f"\n{mode.upper()} 模式:")
        for tool, args in dangerous:
            permission = pm.check_permission(tool, args, mode=mode)
            status = "✅ deny" if permission == "deny" else f"❌ {permission}"
            print(f"  {status:15} - {tool:10} - {str(args)[:40]}")

    print()


def test_mode_switching():
    """测试模式切换"""
    print("=" * 70)
    print("测试 4: 模式切换")
    print("=" * 70)

    pm = PermissionManager()

    print("\n初始模式:", pm.mode)

    pm.set_mode("ask")
    print("切换后:", pm.mode)

    pm.set_mode("auto")
    print("切换后:", pm.mode)

    # 测试无效模式
    try:
        pm.set_mode("invalid")
        print("❌ 应该抛出错误")
    except ValueError as e:
        print(f"✅ 正确拒绝无效模式: {e}")

    print()


if __name__ == "__main__":
    print("\n" + "🔐" * 35)
    print("新权限系统测试")
    print("🔐" * 35 + "\n")

    try:
        test_view_operations()
        test_edit_operations()
        test_dangerous_commands()
        test_mode_switching()

        print("=" * 70)
        print("🎉 所有测试完成！")
        print("=" * 70)

    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
