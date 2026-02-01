"""
工具加载器 - 自动加载所有工具（MCP + Skills + 内置）
"""

import json
from pathlib import Path
from typing import List, Dict, Any


class ToolLoader:
    """统一的工具加载器"""

    def __init__(self, project_root: Path = None, enable_permissions: bool = True):
        """
        初始化工具加载器

        Args:
            project_root: 项目根目录
            enable_permissions: 是否启用权限系统
        """
        if project_root is None:
            # 自动检测项目根目录
            current = Path(__file__).parent
            self.project_root = current.parent.parent
        else:
            self.project_root = Path(project_root)

        self.skills_dir = self.project_root / "skills"
        self.tools = []
        self.tool_executors = {}  # 工具名 -> 执行函数

        # 初始化权限管理器
        self.enable_permissions = enable_permissions
        if enable_permissions:
            from agent.core.permission_manager import PermissionManager
            self.permission_manager = PermissionManager()
        else:
            self.permission_manager = None

    def load_all(self) -> List[Dict[str, Any]]:
        """
        加载所有工具

        Returns:
            工具列表（OpenAI format）
        """
        self.tools = []
        self.tool_executors = {}

        print("Loading tools...")

        # 1. 加载 MCP 工具
        self._load_mcp_tools()

        # 2. 加载 Skills
        self._load_skills()

        # 3. 加载内置工具（Bash）
        self._load_builtin_tools()

        print(f"\nOK 加载完成，共 {len(self.tools)} 个工具\n")

        return self.tools

    def _load_mcp_tools(self):
        """加载 MCP 工具"""
        try:
            from agent.tools.mcp_manager import MCPManager

            print("\n 加载 MCP 工具...")
            # 使用项目根目录下的 mcp-servers 目录（绝对路径）
            mcp_servers_dir = str(self.project_root / "mcp-servers")
            manager = MCPManager(servers_dir=mcp_servers_dir)

            mcp_tools = manager.get_all_tools()
            if mcp_tools:
                self.tools.extend(mcp_tools)
                print(f"   OK MCP 工具: {len(mcp_tools)} 个")

                # 保存 manager 用于调用
                self.tool_executors['_mcp_manager'] = manager
            else:
                print(f"   Warning:  未找到 MCP 工具")

        except Exception as e:
            print(f"   Error: MCP 加载失败: {e}")

    def _load_skills(self):
        """加载 Skills（.md 文件）"""
        print("\n 加载 Skills...")

        if not self.skills_dir.exists():
            print(f"   Warning:  Skills 目录不存在: {self.skills_dir}")
            return

        skill_count = 0

        # 递归查找所有 .md 文件
        for md_file in self.skills_dir.rglob("*.md"):
            try:
                skill = self._parse_skill(md_file)
                if skill:
                    self.tools.append(skill['tool_def'])
                    self.tool_executors[skill['tool_name']] = skill['executor']
                    skill_count += 1
                    print(f"   OK {skill['name']}")

            except Exception as e:
                print(f"   Error: 解析失败 {md_file.name}: {e}")

        if skill_count > 0:
            print(f"    Skills: {skill_count} 个")
        else:
            print(f"   Warning:  未找到 Skills")

    def _parse_skill(self, md_file: Path) -> Dict[str, Any] | None:
        """
        解析 Skill .md 文件

        格式:
        ---
        name: skill-name
        description: Skill description
        ---
        Full content...

        Returns:
            解析后的 skill 信息
        """
        content = md_file.read_text(encoding='utf-8')

        # 检查是否有 YAML frontmatter
        if not content.startswith('---'):
            return None

        # 提取 frontmatter
        parts = content.split('---', 2)
        if len(parts) < 3:
            return None

        frontmatter = parts[1].strip()
        full_content = parts[2].strip()

        # 简单解析 YAML（只解析 name 和 description）
        metadata = {}
        for line in frontmatter.split('\n'):
            if ':' in line:
                key, value = line.split(':', 1)
                metadata[key.strip()] = value.strip()

        name = metadata.get('name')
        description = metadata.get('description', '')

        if not name:
            return None

        # 工具名称格式：skill__<name>
        tool_name = f"skill__{name.replace('-', '_')}"

        # 创建工具定义
        tool_def = {
            "type": "function",
            "function": {
                "name": tool_name,
                "description": description,
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "查询或任务描述"
                        }
                    },
                    "required": ["query"]
                }
            }
        }

        # 创建执行器（返回全文）
        def skill_executor(query: str) -> str:
            """Skill 执行器 - 返回完整内容"""
            return f"=== Skill: {name} ===\n\n{full_content}"

        return {
            "name": name,
            "tool_name": tool_name,
            "tool_def": tool_def,
            "executor": skill_executor,
            "file": md_file
        }

    def _load_builtin_tools(self):
        """加载内置工具"""
        print("\n  加载内置工具...")

        # 1. Bash Tool
        try:
            from agent.tools.bash_tool import BashTool
            bash = BashTool(timeout=300)  # 5 分钟超时
            self.tools.append(bash.get_tool_definition())
            self.tool_executors['bash'] = bash.execute
            print("   OK Bash")
        except Exception as e:
            print(f"   Error: Bash 加载失败: {e}")

        # 2. Read Tool
        try:
            from agent.tools.read_tool import ReadTool
            read = ReadTool()
            self.tools.append(read.get_tool_definition())
            self.tool_executors['read'] = read.execute
            print("   OK Read")
        except Exception as e:
            print(f"   Error: Read 加载失败: {e}")

        # 3. Write Tool
        try:
            from agent.tools.write_tool import WriteTool
            write = WriteTool()
            self.tools.append(write.get_tool_definition())
            self.tool_executors['write'] = write.execute
            print("   OK Write")
        except Exception as e:
            print(f"   Error: Write 加载失败: {e}")

        # 4. Edit Tool
        try:
            from agent.tools.edit_tool import EditTool
            edit = EditTool()
            self.tools.append(edit.get_tool_definition())
            self.tool_executors['edit'] = edit.execute
            print("   OK Edit")
        except Exception as e:
            print(f"   Error: Edit 加载失败: {e}")

        # 5. Glob Tool
        try:
            from agent.tools.glob_tool import GlobTool
            glob_tool = GlobTool()
            self.tools.append(glob_tool.get_tool_definition())
            self.tool_executors['glob'] = glob_tool.execute
            print("   OK Glob")
        except Exception as e:
            print(f"   Error: Glob 加载失败: {e}")

        # 6. Grep Tool
        try:
            from agent.tools.grep_tool import GrepTool
            grep = GrepTool()
            self.tools.append(grep.get_tool_definition())
            self.tool_executors['grep'] = grep.execute
            print("   OK Grep")
        except Exception as e:
            print(f"   Error: Grep 加载失败: {e}")

    def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Any:
        """
        执行工具

        Args:
            tool_name: 工具名称
            arguments: 工具参数

        Returns:
            执行结果
        """
        # ========================================
        # 权限检查
        # ========================================
        if self.enable_permissions and self.permission_manager:
            permission = self.permission_manager.check_permission(tool_name, arguments)

            # 拒绝
            if permission == "deny":
                return {
                    "error": "Permission denied",
                    "tool": tool_name,
                    "reason": "This operation is blocked by permission rules"
                }

            # 询问用户
            if permission == "ask":
                result = self.permission_manager.ask_user(tool_name, arguments)

                # 检查是否是重试请求（带额外指令）
                if isinstance(result, dict) and "retry_with_context" in result:
                    return {
                        "retry_with_context": result["retry_with_context"],
                        "tool": tool_name,
                        "args": arguments
                    }

                # 传统的允许/拒绝
                if not result:
                    return {
                        "error": "Permission denied by user",
                        "tool": tool_name
                    }

        # ========================================
        # 执行工具
        # ========================================
        # 内置工具（文件操作）
        if tool_name == "read":
            executor = self.tool_executors.get('read')
            if executor:
                return executor(
                    arguments.get('file_path'),
                    arguments.get('offset', 0),
                    arguments.get('limit', 2000)
                )
            else:
                return {"error": "Read tool not available"}

        elif tool_name == "write":
            executor = self.tool_executors.get('write')
            if executor:
                return executor(
                    arguments.get('file_path'),
                    arguments.get('content')
                )
            else:
                return {"error": "Write tool not available"}

        elif tool_name == "edit":
            executor = self.tool_executors.get('edit')
            if executor:
                return executor(
                    arguments.get('file_path'),
                    arguments.get('old_string'),
                    arguments.get('new_string'),
                    arguments.get('replace_all', False)
                )
            else:
                return {"error": "Edit tool not available"}

        elif tool_name == "glob":
            executor = self.tool_executors.get('glob')
            if executor:
                return executor(
                    arguments.get('pattern'),
                    arguments.get('path')
                )
            else:
                return {"error": "Glob tool not available"}

        elif tool_name == "grep":
            executor = self.tool_executors.get('grep')
            if executor:
                return executor(
                    arguments.get('pattern'),
                    arguments.get('path'),
                    arguments.get('glob'),
                    arguments.get('output_mode', 'files_with_matches'),
                    arguments.get('case_insensitive', False),
                    arguments.get('show_line_numbers', True),
                    arguments.get('context_after'),
                    arguments.get('context_before'),
                    arguments.get('context')
                )
            else:
                return {"error": "Grep tool not available"}

        # Bash 工具
        elif tool_name == "bash":
            executor = self.tool_executors.get('bash')
            if executor:
                return executor(arguments.get('command', ''))
            else:
                return {"error": "Bash tool not available"}

        # MCP 工具
        elif tool_name.startswith("mcp__"):
            manager = self.tool_executors.get('_mcp_manager')
            if manager:
                return manager.call_tool(tool_name, arguments)
            else:
                return {"error": "MCP Manager not available"}

        # Skill 工具
        elif tool_name.startswith("skill__"):
            executor = self.tool_executors.get(tool_name)
            if executor:
                return executor(arguments.get('query', ''))
            else:
                return {"error": f"Skill not found: {tool_name}"}

        else:
            return {"error": f"Unknown tool: {tool_name}"}

    def get_tools(self) -> List[Dict[str, Any]]:
        """获取所有工具列表"""
        return self.tools


# ============================================
# 使用示例
# ============================================

if __name__ == "__main__":
    # Add project root to path
    import sys
    project_root = Path(__file__).parent.parent.parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

    print("=" * 70)
    print("Tool Loader Test")
    print("=" * 70)

    loader = ToolLoader()
    tools = loader.load_all()

    print("\n" + "=" * 70)
    print("Tool List")
    print("=" * 70)

    # Group by type
    mcp_tools = [t for t in tools if t['function']['name'].startswith('mcp__')]
    skill_tools = [t for t in tools if t['function']['name'].startswith('skill__')]
    builtin_tools = [t for t in tools if not t['function']['name'].startswith(('mcp__', 'skill__'))]

    if mcp_tools:
        print(f"\nMCP Tools ({len(mcp_tools)}):")
        for tool in mcp_tools[:5]:
            print(f"   - {tool['function']['name']}")
        if len(mcp_tools) > 5:
            print(f"   ... and {len(mcp_tools) - 5} more")

    if skill_tools:
        print(f"\nSkills ({len(skill_tools)}):")
        for tool in skill_tools:
            name = tool['function']['name']
            desc = tool['function']['description'][:50]
            print(f"   - {name}: {desc}...")

    if builtin_tools:
        print(f"\nBuiltin Tools ({len(builtin_tools)}):")
        for tool in builtin_tools:
            print(f"   - {tool['function']['name']}")

    print(f"\nTotal: {len(tools)} tools loaded")
