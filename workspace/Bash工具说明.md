# Bash Tool 使用说明

## ❓ 你的问题

### Q1: Claude Code 的 Bash 是 Tool 还是 MCP？

**答案：Bash 是内置 Tool**

```
Claude Code 架构：

内置 Tools (Built-in):
├── Bash Tool          ✅ 执行命令
├── Read Tool          读取文件
├── Write Tool         写入文件
├── Edit Tool          编辑文件
└── ...

外部 MCP Servers:
├── Filesystem MCP     文件操作（通过 MCP 协议）
├── Git MCP           Git 操作
├── Database MCP      数据库操作
└── ...
```

**为什么是 Tool 而不是 MCP？**
- Bash 是核心功能，所有场景都需要
- 直接集成更快、更可靠
- 不需要额外的进程管理

---

### Q2: Windows 上 VS Code 如何运行 Bash？

你的 VS Code 能运行 bash 有 **3 种可能**：

#### ✅ 可能 1: Git Bash（最常见）

安装 Git for Windows 时自动安装。

**验证：**
```bash
which bash
# 输出: /usr/bin/bash 或 C:/Program Files/Git/usr/bin/bash
```

#### ✅ 可能 2: WSL (Windows Subsystem for Linux)

安装了 Linux 子系统。

**验证：**
```bash
uname -a
# 输出包含 "Microsoft" 和 "WSL"
```

#### ✅ 可能 3: VS Code Terminal Profile

配置了 bash 作为默认 shell。

**查看：**
1. `Ctrl + Shift + P`
2. "Terminal: Select Default Profile"
3. 查看选择的 shell

---

## 🚀 使用 Bash Tool

### 快速开始

```bash
# 测试 Bash Tool
python workspace/测试bash工具.py

# 完整演示（Bash + MCP）
python workspace/完整agent演示.py
```

### 代码示例

```python
from agent.tools.bash_tool import BashTool

# 1. 初始化
bash = BashTool()

# 2. 执行命令
result = bash.execute("ls -la")

# 3. 查看结果
if result['success']:
    print(result['stdout'])
else:
    print(result['error'])
```

### 与 LLM 集成

```python
from agent.tools.bash_tool import BashTool
from agent.core.llm import LLMClient

# 初始化
bash = BashTool()
llm = LLMClient()

# 获取工具定义
tools = [bash.get_tool_definition()]

# LLM 调用
response = llm.generate_with_tools(messages, tools)

# 执行 bash 命令
if response.tool_calls:
    for tc in response.tool_calls:
        args = json.loads(tc.function.arguments)
        result = bash.execute(args['command'])
```

---

## 🔧 Bash Tool 特性

### 自动检测 Shell

```python
Windows:
├── 优先使用 Git Bash
├── 其次使用 WSL
└── 后备使用 CMD

Linux/Mac:
└── 使用 Bash
```

### 安全特性

- ✅ 超时保护（默认 30 秒）
- ✅ 错误捕获
- ✅ 标准输出/错误输出分离

### 返回格式

```python
{
    "success": True/False,
    "stdout": "标准输出",
    "stderr": "错误输出",
    "returncode": 0,
    "command": "执行的命令"
}
```

---

## 📊 MCP vs Bash Tool 对比

| 特性 | Filesystem MCP | Bash Tool |
|------|----------------|-----------|
| **类型** | 外部 MCP Server | 内置 Tool |
| **功能** | 文件操作 | 任意命令 |
| **安全性** | 限制目录 | 完全访问 |
| **速度** | 中等（进程通信） | 快（直接调用） |
| **配置** | 需要配置 | 开箱即用 |
| **跨平台** | ✅ 自动适配 | ⚠️ 命令需调整 |

---

## 💡 使用建议

### 什么时候用 MCP？

- ✅ 文件操作（读写、列目录）
- ✅ 需要安全隔离（限制访问目录）
- ✅ 标准化操作

### 什么时候用 Bash Tool？

- ✅ 需要运行特定命令（git, npm, python...）
- ✅ 系统管理操作
- ✅ 自定义脚本执行
- ✅ MCP 不支持的操作

### 最佳实践：两者结合

```python
from agent.tools.bash_tool import BashTool
from agent.tools.mcp_manager import MCPManager

# 初始化两者
bash = BashTool()
mcp_manager = MCPManager()

# 获取所有工具
tools = [bash.get_tool_definition()]
tools.extend(mcp_manager.get_all_tools())

# 现在 Agent 拥有完整能力！
# - 文件操作（MCP）
# - 命令执行（Bash）
# - 像 Claude Code 一样强大
```

---

## 🎯 实际应用场景

### 场景 1: 项目初始化

```bash
# Bash Tool 执行
git clone https://...
cd project
npm install
python -m venv venv
```

### 场景 2: 文件分析

```python
# MCP 读取文件
content = mcp.read_file("data.json")

# Bash 处理数据
result = bash.execute("python analyze.py data.json")
```

### 场景 3: 自动化部署

```bash
# Bash Tool 执行
git pull
pip install -r requirements.txt
python manage.py migrate
systemctl restart app
```

---

## 🐛 常见问题

### Q: Windows 上 bash 命令不工作？

**解决方案：**
1. 安装 Git for Windows
2. 或使用 WSL
3. 或将命令改为 Windows 格式（dir 代替 ls）

### Q: 命令超时怎么办？

```python
# 增加超时时间
bash = BashTool(timeout=60)  # 60 秒
```

### Q: 如何在特定目录执行？

```python
# 方式 1: cd 命令
bash.execute("cd /path && ls")

# 方式 2: 修改 BashTool（高级）
# 在 execute() 方法中设置 cwd 参数
```

---

## 📚 相关文件

| 文件 | 说明 |
|------|------|
| `agent/tools/bash_tool.py` | Bash Tool 实现 |
| `workspace/测试bash工具.py` | 测试脚本 |
| `workspace/完整agent演示.py` | 完整演示 |

---

## 🎉 总结

1. **Bash Tool 是内置工具**，像 Claude Code 一样
2. **Windows 上可以用**，自动检测 Git Bash/WSL/CMD
3. **与 MCP 互补**，两者结合最强大
4. **已经可以使用**，运行测试脚本即可！

```bash
# 立即尝试
python workspace/测试bash工具.py
```
