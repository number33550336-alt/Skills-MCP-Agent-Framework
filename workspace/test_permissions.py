"""
权限系统测试脚本
测试 PermissionManager 和 ToolLoader 的权限控制功能
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from agent.core.tool_loader import ToolLoader


def test_permissions():
    """测试权限系统"""

    print("=" * 70)
    print("权限系统测试")
    print("=" * 70)

    # 初始化 ToolLoader（启用权限）
    loader = ToolLoader(enable_permissions=True)
    loader.load_all()

    print("\n" + "=" * 70)
    print("测试场景")
    print("=" * 70)

    # 测试用例
    test_cases = [
        {
            "name": "测试 1: 读取文件 (应该自动允许)",
            "tool": "read",
            "args": {"file_path": "./README.md"},
            "expected": "allow"
        },
        {
            "name": "测试 2: 安全的 bash 命令 (应该自动允许)",
            "tool": "bash",
            "args": {"command": "git status"},
            "expected": "allow"
        },
        {
            "name": "测试 3: 危险的 bash 命令 (应该被拒绝)",
            "tool": "bash",
            "args": {"command": "rm -rf /"},
            "expected": "deny"
        },
        {
            "name": "测试 4: 写入文件 (应该询问)",
            "tool": "write",
            "args": {"file_path": "./workspace/test.txt", "content": "Hello"},
            "expected": "ask"
        },
        {
            "name": "测试 5: git push (应该询问)",
            "tool": "bash",
            "args": {"command": "git push origin main"},
            "expected": "ask"
        },
        {
            "name": "测试 6: 读取 .env 文件 (应该被拒绝)",
            "tool": "read",
            "args": {"file_path": ".env"},
            "expected": "deny"
        },
    ]

    for i, test in enumerate(test_cases, 1):
        print(f"\n{'-'*70}")
        print(f"⚡ {test['name']}")
        print(f"{'-'*70}")

        # 检查权限
        permission = loader.permission_manager.check_permission(
            test['tool'],
            test['args']
        )

        print(f"权限检查结果: {permission}")
        print(f"预期结果: {test['expected']}")

        # 验证
        if permission == test['expected']:
            print("✅ 测试通过")
        else:
            print("❌ 测试失败")

        # 如果需要询问，模拟执行（但不真正询问）
        if permission == "ask":
            print("ℹ️  (实际运行时会询问用户)")

    print("\n" + "=" * 70)
    print("测试完成")
    print("=" * 70)

    # 测试会话缓存
    print("\n" + "=" * 70)
    print("测试会话缓存功能")
    print("=" * 70)

    pm = loader.permission_manager

    # 添加到会话白名单
    print("\n添加 'git push' 到会话白名单...")
    signature = pm._get_signature("bash", {"command": "git push"})
    pm.session_allowed.add(signature)

    # 再次检查
    permission = pm.check_permission("bash", {"command": "git push"})
    print(f"检查结果: {permission}")

    if permission == "allow":
        print("✅ 会话缓存工作正常")
    else:
        print("❌ 会话缓存失败")

    # 清除缓存
    pm.clear_session_cache()
    permission = pm.check_permission("bash", {"command": "git push"})
    print(f"\n清除缓存后检查结果: {permission}")

    if permission == "ask":
        print("✅ 清除缓存成功")
    else:
        print("❌ 清除缓存失败")


def test_permission_modes():
    """测试不同的权限模式"""

    print("\n" + "=" * 70)
    print("测试权限模式")
    print("=" * 70)

    from agent.core.permission_manager import PermissionManager

    pm = PermissionManager()

    # 测试写操作在不同模式下的行为
    tool = "write"
    args = {"file_path": "./unknown.txt", "content": "test"}

    # default 模式
    pm.set_mode("default")
    permission = pm.check_permission(tool, args, mode="default")
    print(f"\ndefault 模式 - write 操作: {permission}")
    assert permission == "ask", "default 模式应该询问写操作"

    # permissive 模式
    pm.set_mode("permissive")
    permission = pm.check_permission(tool, args, mode="permissive")
    print(f"permissive 模式 - write 操作: {permission}")
    assert permission == "ask", "permissive 模式未匹配规则也应该询问"

    print("\n✅ 权限模式测试通过")


def test_glob_patterns():
    """测试 glob 模式匹配"""

    print("\n" + "=" * 70)
    print("测试 Glob 模式匹配")
    print("=" * 70)

    from agent.core.permission_manager import PermissionManager

    pm = PermissionManager()

    # 测试用例
    patterns = [
        ("bash:git *", "bash", {"command": "git push"}, True),
        ("bash:git *", "bash", {"command": "gitignore"}, False),
        ("read:./src/**", "read", {"file_path": "./src/a/b/c.py"}, True),
        ("read:./src/**", "read", {"file_path": "./test/a.py"}, False),
        ("bash:npm run *", "bash", {"command": "npm run test"}, True),
    ]

    for pattern, tool, args, expected in patterns:
        result = pm._match_rule(pattern, tool, args)
        status = "✅" if result == expected else "❌"
        print(f"{status} Pattern: {pattern:30} | Match: {result:5} | Expected: {expected}")

        if result != expected:
            print(f"   Tool: {tool}, Args: {args}")


if __name__ == "__main__":
    print("\n" + "🔐" * 35)
    print("权限系统完整测试套件")
    print("🔐" * 35)

    try:
        # 基础权限测试
        test_permissions()

        # 权限模式测试
        test_permission_modes()

        # Glob 模式测试
        test_glob_patterns()

        print("\n" + "=" * 70)
        print("🎉 所有测试完成！")
        print("=" * 70)

    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
