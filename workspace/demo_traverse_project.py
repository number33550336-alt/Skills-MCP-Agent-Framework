"""
演示：使用 Filesystem MCP 遍历项目
"""

import sys
import json
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))


def print_tree(path, prefix="", is_last=True):
    """
    递归打印目录树

    Args:
        path: 当前路径（相对于项目根目录）
        prefix: 前缀（用于缩进）
        is_last: 是否是最后一个项目
    """
    connector = "└── " if is_last else "├── "
    print(f"{prefix}{connector}{path}")
    return "    " if is_last else "│   "


def main():
    """主函数 - 遍历项目"""

    print("=" * 70)
    print("🗂️  使用 Filesystem MCP 遍历项目")
    print("=" * 70)

    try:
        from agent.tools.mcp_manager import MCPManager

        # 1. 初始化 MCP Manager
        print("\n📦 步骤 1: 初始化 MCP Manager")
        manager = MCPManager()

        # 2. 检查连接状态
        status = manager.get_server_status()
        print(f"\n✅ MCP Servers 状态:")
        print(f"   - 已连接: {status['connected']}/{status['total']}")

        if status['connected'] == 0:
            print("\n❌ 没有连接的 MCP server")
            print("💡 请先运行: python test_filesystem.py")
            return False

        # 3. 获取所有工具
        tools = manager.get_all_tools()
        print(f"\n🔧 可用工具: {len(tools)} 个")

        # 查找 list_directory 工具
        list_tool = None
        for tool in tools:
            if 'list' in tool['function']['name'].lower() and 'directory' in tool['function']['name'].lower():
                list_tool = tool['function']['name']
                break

        if not list_tool:
            print("\n❌ 未找到 list_directory 工具")
            print("💡 可用工具:")
            for tool in tools[:5]:
                print(f"   - {tool['function']['name']}")
            return False

        print(f"\n✅ 找到工具: {list_tool}")

        # 4. 遍历项目根目录
        print("\n" + "=" * 70)
        print("📂 项目结构:")
        print("=" * 70)

        root_path = "."  # 项目根目录

        # 调用 MCP 工具列出根目录
        print(f"\n🔍 调用 MCP 工具: {list_tool}")
        print(f"   参数: path = '{root_path}'")

        result = manager.call_tool(list_tool, {"path": root_path})

        # 5. 解析和显示结果
        print("\n📋 结果:")
        print("-" * 70)

        if isinstance(result, dict):
            if 'error' in result:
                print(f"❌ 错误: {result['error']}")
                return False

            # 打印原始结果（调试用）
            print("\n📄 原始返回数据:")
            print(json.dumps(result, indent=2, ensure_ascii=False))

            # 尝试解析不同的返回格式
            entries = None

            # 格式 1: {entries: [...]}
            if 'entries' in result:
                entries = result['entries']
            # 格式 2: {content: [{text: "..."}]}
            elif 'content' in result:
                content = result['content']
                if isinstance(content, list) and len(content) > 0:
                    if 'text' in content[0]:
                        # 尝试解析文本内容
                        try:
                            entries = json.loads(content[0]['text'])
                        except:
                            entries = content[0]['text'].split('\n')
            # 格式 3: 直接是列表
            elif isinstance(result, list):
                entries = result

            if entries:
                print("\n\n🗂️  目录内容:")
                print("=" * 70)

                dirs = []
                files = []

                for entry in entries:
                    if isinstance(entry, dict):
                        name = entry.get('name', entry.get('path', str(entry)))
                        is_dir = entry.get('type') == 'directory' or entry.get('isDirectory', False)
                    else:
                        name = str(entry)
                        is_dir = not ('.' in name)  # 简单判断

                    if is_dir:
                        dirs.append(name)
                    else:
                        files.append(name)

                # 显示目录
                if dirs:
                    print("\n📁 目录:")
                    for d in sorted(dirs):
                        print(f"   📁 {d}/")

                # 显示文件
                if files:
                    print("\n📄 文件:")
                    for f in sorted(files):
                        # 判断文件类型图标
                        if f.endswith('.py'):
                            icon = '🐍'
                        elif f.endswith('.md'):
                            icon = '📖'
                        elif f.endswith('.json'):
                            icon = '⚙️'
                        elif f.endswith('.txt'):
                            icon = '📝'
                        else:
                            icon = '📄'
                        print(f"   {icon} {f}")

                print(f"\n📊 统计: {len(dirs)} 个目录, {len(files)} 个文件")

            # 6. 深入遍历关键目录
            print("\n" + "=" * 70)
            print("🔍 深入遍历关键目录")
            print("=" * 70)

            key_dirs = ['agent', 'skills', 'mcp-servers', 'workspace']

            for dir_name in key_dirs:
                print(f"\n📂 {dir_name}/")
                try:
                    dir_result = manager.call_tool(list_tool, {"path": dir_name})

                    # 解析结果
                    dir_entries = None
                    if isinstance(dir_result, dict):
                        if 'entries' in dir_result:
                            dir_entries = dir_result['entries']
                        elif 'content' in dir_result:
                            content = dir_result['content']
                            if isinstance(content, list) and len(content) > 0:
                                if 'text' in content[0]:
                                    try:
                                        dir_entries = json.loads(content[0]['text'])
                                    except:
                                        dir_entries = content[0]['text'].split('\n')

                    if dir_entries:
                        for entry in dir_entries[:10]:  # 最多显示 10 个
                            if isinstance(entry, dict):
                                name = entry.get('name', str(entry))
                                is_dir = entry.get('type') == 'directory' or entry.get('isDirectory', False)
                            else:
                                name = str(entry)
                                is_dir = not ('.' in name)

                            icon = "📁" if is_dir else "📄"
                            print(f"   {icon} {name}")

                        if len(dir_entries) > 10:
                            print(f"   ... 还有 {len(dir_entries) - 10} 个项目")
                    else:
                        print("   (空目录或无法读取)")

                except Exception as e:
                    print(f"   ❌ 读取失败: {e}")

        else:
            print(f"返回结果: {result}")

        print("\n" + "=" * 70)
        print("✅ 遍历完成！")
        print("=" * 70)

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
    success = main()

    print("\n" + "=" * 70)
    print("💡 提示:")
    print("=" * 70)
    print("这个脚本展示了如何使用 MCP Manager 调用 filesystem 工具。")
    print("你可以用同样的方式调用其他工具来：")
    print("  - 读取文件: mcp__filesystem__read_file")
    print("  - 写入文件: mcp__filesystem__write_file")
    print("  - 创建目录: mcp__filesystem__create_directory")
    print("  - 等等...")
    print("=" * 70)

    sys.exit(0 if success else 1)
