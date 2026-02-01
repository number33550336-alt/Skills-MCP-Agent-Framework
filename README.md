# Skills-MCP Agent Framework

> 🚀 轻量级、可扩展的 Agent 框架，复现 Claude Code 核心能力

[English](#english-version) | [中文](#中文版本)

---

## 中文版本

### 📖 项目背景

当前 AI Agent 开发面临的挑战：

- **MCP (Model Context Protocol) 生态蓬勃发展** - 越来越多的工具和服务通过 MCP 提供 AI 集成能力
- **Skills 插件系统成为主流** - 可扩展的技能系统让 Agent 更加灵活强大
- **Claude Code 引领潮流** - Anthropic 官方 CLI 工具展示了优秀的 Agent 设计范式
- **现有框架过于复杂** - LangChain、AutoGPT 等框架学习曲线陡峭，难以定制和理解内部实现

**这个项目就是为了解决这些痛点而生。**

我们提供一个**简洁、透明、可理解**的 Agent 框架，让你能够：
- 🔍 深入理解 Claude Code 核心能力的实现原理
- 🛠️ 快速打造符合自己需求的可编排 Agent
- 🔌 无缝集成 MCP servers 和 Skills
- 🔐 完善的权限控制系统，安全可控
- 📚 学习 Agent 系统的最佳实践

### 🎯 核心功能

本项目复现了 Claude Code 的关键能力：

| 功能模块 | 说明 | 状态 |
|---------|------|------|
| 🖥️ **Bash 执行** | 跨平台命令行操作，支持超时控制 | ✅ |
| 📁 **文件操作** | Read/Write/Edit/Glob/Grep | ✅ |
| 🤔 **ReAct 推理** | Thought-Action-Observation 循环 | ✅ |
| 🔌 **MCP 集成** | 自动发现和连接 MCP servers | ✅ |
| 🛠️ **Skills 系统** | 零配置加载 Markdown skills | ✅ |
| 🔐 **权限控制** | ask/auto 模式，会话级缓存 | ✅ |
| 💾 **上下文管理** | 智能压缩，支持长对话 | ✅ |

### 🏗️ 关键技术实现

#### 1️⃣ Bash 执行器

**核心文件**: [agent/tools/bash_tool.py](agent/tools/bash_tool.py:1)

**跨平台支持**：
- Windows：自动检测 Git Bash → WSL → cmd
- Linux/Mac：使用标准 bash

**安全机制**：
- 超时控制（默认 300 秒）
- 输出长度限制（50K 字符，对齐 Claude Code）
- stdout/stderr 分离捕获

---

#### 2️⃣ 文件操作系统

**核心文件**: [agent/tools/](agent/tools/) - read_tool.py, write_tool.py, edit_tool.py, glob_tool.py, grep_tool.py

**主要功能**：

| 工具 | 功能 | 特性 |
|-----|------|------|
| **Read** | 读取文件 | 带行号格式、支持 offset/limit、自动编码检测 |
| **Write** | 写入文件 | 原子写入（先写临时文件再替换） |
| **Edit** | 精确替换 | 验证唯一性、支持 replace_all |
| **Glob** | 文件匹配 | 支持 `**/*.py` 等模式 |
| **Grep** | 内容搜索 | 正则搜索、支持上下文显示 |

**安全机制**：
- 原子写入（防止写入中断导致文件损坏）
- 编码自动检测（utf-8/gbk）
- 唯一性验证（Edit 工具）

---

#### 3️⃣ ReAct 推理循环

**核心文件**: [agent/core/main.py](agent/core/main.py:79)

**执行流程**：

```
用户输入: "帮我分析项目结构"
    ↓
┌─────────────────────────────────────┐
│ Turn 1: 思考 + 工具调用              │
│ - Thought: "需要列出所有 Python 文件" │
│ - Action: glob("**/*.py")            │
│ - Observation: [10 files found]      │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ Turn 2: 思考 + 工具调用              │
│ - Thought: "需要读取主要模块"        │
│ - Action: read("agent/core/main.py") │
│ - Observation: [file content]        │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ Turn 3: 最终回答                     │
│ - No tool calls                      │
│ - Final Answer: "项目结构分析..."    │
└─────────────────────────────────────┘
```

**关键特性**：
- 多轮工具调用（最多 50 轮）
- 自动循环，直到任务完成
- 防止死循环（最大轮次限制）
- 支持重试机制（用户可添加额外指令）

---

#### 4️⃣ MCP 自动集成

**核心文件**:
- [agent/tools/mcp_manager.py](agent/tools/mcp_manager.py:1) - MCP 管理器
- [agent/discovery/mcp_scanner.py](agent/discovery/mcp_scanner.py:1) - MCP 扫描器

**自动发现流程**：

```
mcp-servers/
├── filesystem/
│   └── package.json      → 识别为 Node.js server
├── weather-api/
│   └── pyproject.toml    → 识别为 Python server
└── custom-tool/
    └── mcp.config.json   → 识别为自定义配置

    ↓ 扫描

自动生成配置 → 连接 Servers → 获取工具列表
```

**检测优先级**：
1. `mcp.config.json` (自定义配置)
2. `package.json` (Node.js)
3. `pyproject.toml` (Python)
4. 可执行文件

**工具命名**：`mcp__<server>__<tool>` (例如: `mcp__filesystem__read_file`)

**关键特性**：
- ✅ 零配置：放入目录即可自动发现
- ✅ 多种格式：支持 Node.js/Python/可执行文件
- ✅ 基于 FastMCP：异步调用，性能优秀
- ✅ 统一接口：所有 MCP 工具使用相同调用方式

---

#### 5️⃣ Skills 系统

**核心文件**: [agent/core/tool_loader.py](agent/core/tool_loader.py:88)

**Markdown Skills 格式**：

```markdown
---
name: python-expert
description: Python 编程专家，提供最佳实践和代码审查
---

# Python Expert Skill

你是一位 Python 编程专家，擅长：
- 代码审查和优化
- 设计模式应用
...
```

**工作原理**：
1. 扫描 `skills/` 目录下的所有 `.md` 文件
2. 解析 YAML Frontmatter 提取 `name` 和 `description`
3. 将完整内容注入到 AI 上下文中
4. 自动生成工具定义：`skill__<name>`

**关键特性**：
- ✅ 零配置：创建 `.md` 文件即可自动加载
- ✅ Markdown 格式：易于编写和维护
- ✅ 完整内容注入：整个文档作为上下文
- ✅ 递归扫描：支持嵌套目录

---

#### 6️⃣ 权限控制系统 ⭐

**核心文件**: [agent/core/permission_manager.py](agent/core/permission_manager.py:1)

这是本项目的**核心创新**，提供完善的权限控制机制。

**两种权限模式**：

| 模式 | 说明 | 适用场景 |
|-----|------|---------|
| **ask** | 编辑前询问，查看自动允许 | 默认模式，安全可控 |
| **auto** | 所有操作自动允许 | 信任环境，快速开发 |

**权限检查流程**：

```
工具调用请求
    ↓
┌─────────────────────┐
│ 1. 检查会话缓存      │
│    - 白名单? → 允许  │
│    - 黑名单? → 拒绝  │
└─────────────────────┘
    ↓
┌─────────────────────┐
│ 2. 检查 deny 规则    │
│    - 匹配? → 拒绝    │
└─────────────────────┘
    ↓
┌─────────────────────┐
│ 3. 检查模式          │
│    - auto? → 允许    │
└─────────────────────┘
    ↓
┌─────────────────────┐
│ 4. 检查 allow 规则   │
│    - 匹配? → 允许    │
└─────────────────────┘
    ↓
┌─────────────────────┐
│ 5. 检查 ask 规则     │
│    - 匹配? → 询问用户│
└─────────────────────┘
    ↓
┌─────────────────────┐
│ 6. 默认行为          │
│    - 查看类 → 允许   │
│    - 编辑类 → 询问   │
└─────────────────────┘
```

**规则配置示例** (`agent/core/permissions.json`)：

```json
{
  "mode": "ask",
  "permissions": {
    "deny": [
      "bash:rm -rf /*",
      "bash:sudo *",
      "write:/etc/*"
    ],
    "allow": [
      "read",
      "glob",
      "grep",
      "bash:git *"
    ],
    "ask": [
      "write",
      "edit",
      "bash"
    ]
  }
}
```

**用户交互**：

```
⚠️  权限请求
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
工具: bash
命令: git push origin main
风险: 🟡 中等
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[A] 允许一次
[Y] 本次会话总是允许
[N] 拒绝
[D] 本次会话总是拒绝
[E] 追加指令后重试
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

**关键特性**：
- ✅ **三层防护**：deny > allow > ask
- ✅ **会话缓存**：避免重复询问
- ✅ **Glob 模式**：灵活的规则匹配 (`bash:rm *`, `write:*.py`)
- ✅ **风险评估**：自动评估操作风险等级（高/中/低）
- ✅ **重试机制**：用户可添加额外指令后重试
- ✅ **可配置**：通过 JSON 文件轻松配置规则

---

#### 7️⃣ 上下文管理

**核心文件**: [agent/core/main.py](agent/core/main.py:59)

**Token 预算管理**：

```
总上下文限制: 70,000 tokens
├── System Prompt: ~500 tokens
├── Tools 定义: ~5,000 tokens
└── History 可用: ~64,500 tokens
```

**智能压缩策略**：

```
当前对话: 150 条消息, 45,000 tokens
    ↓
压缩触发（超过可用 tokens）
    ↓
┌────────────────────────────────┐
│ 保留最近 10 轮对话（完整）      │
│ 旧对话 → 调用 LLM 生成结构化摘要│
└────────────────────────────────┘
    ↓
结构化摘要包含 6 个维度：
1. task_timeline - 因果链步骤
2. skill_deltas - 关键工具调用
3. important_files - 文件清单
4. current_state - 当前状态
5. error_memory - 错误记忆
6. critical_user_intents - 关键意图
    ↓
压缩后: 1 条摘要 + 10 条最近消息, 8,000 tokens
压缩率: 82%
```

**关键特性**：
- ✅ 自动监控 token 使用量
- ✅ 结构化摘要（保留关键信息）
- ✅ 保留最近对话（避免信息丢失）
- ✅ 因果链完整（确保上下文连贯）

---

### 📁 项目结构

```
skills-mcp-beta/
├── agent/
│   ├── core/
│   │   ├── llm.py                  # LLM 调用封装
│   │   ├── main.py                 # Agent 主编排器
│   │   ├── tool_loader.py          # 统一工具加载器
│   │   ├── permission_manager.py   # 权限管理器 ⭐
│   │   └── permissions.json        # 权限配置文件
│   ├── tools/
│   │   ├── bash_tool.py            # Bash 执行器
│   │   ├── read_tool.py            # 文件读取
│   │   ├── write_tool.py           # 文件写入
│   │   ├── edit_tool.py            # 文件编辑
│   │   ├── glob_tool.py            # 文件匹配
│   │   ├── grep_tool.py            # 内容搜索
│   │   └── mcp_manager.py          # MCP 管理器
│   └── discovery/
│       ├── mcp_scanner.py          # MCP server 扫描
│       └── skills_loader.py        # Skills 加载
│
├── mcp-servers/                    # MCP servers 目录
├── skills/                         # Skills 目录
├── workspace/                      # 工作空间
├── requirements.txt                # Python 依赖
└── README.md                       # 本文件
```

### 🚀 快速开始

#### 1. 安装依赖

```bash
git clone <your-repo-url>
cd skills-mcp-beta
pip install -r requirements.txt
```

#### 2. 配置 API Key

编辑 [agent/core/llm.py](agent/core/llm.py:6)，填入你的 API Key。

#### 3. 运行 Agent

```bash
python agent/core/main.py
```

#### 4. 权限模式设置

启动后，输入 `/admin` 可切换权限模式：

```
👤 你: /admin

🔐 权限模式设置
  [1] ask - 编辑前询问（默认，安全）
  [2] auto - 自动编辑（快速开发）

选择 (1/2): 2
✅ 已切换为: auto 模式
```

### 📦 添加自己的工具

#### 添加 MCP Server

```bash
# 方法 1: Git clone
cd mcp-servers
git clone https://github.com/your/mcp-server.git

# 方法 2: 自定义配置
mkdir my-server
cat > my-server/mcp.config.json << EOF
{
  "type": "stdio",
  "command": "python",
  "args": ["-m", "my_server"]
}
EOF
```

#### 添加 Skill

```bash
mkdir -p skills/my-skill
cat > skills/my-skill/skill.md << EOF
---
name: my-skill
description: 我的自定义 Skill
---

# My Custom Skill
完整的 Skill 内容...
EOF
```

### 🧪 测试

```bash
python workspace/test_permissions.py  # 测试权限系统
python workspace/test_mcp.py          # 测试 MCP 连接
python workspace/test_filesystem.py   # 测试文件操作
```

### 📚 学习路径

1. **入门**: 运行 `python agent/core/main.py` 体验交互式 Agent
2. **进阶**: 阅读 [agent/core/main.py](agent/core/main.py:1) 理解 ReAct 实现
3. **深入**: 阅读 [agent/core/permission_manager.py](agent/core/permission_manager.py:1) 理解权限控制
4. **实战**: 创建自己的 Skills 和 MCP servers

### 🤝 贡献

欢迎提交 PR 和 Issues！

### 📄 许可证

MIT License

### 🙏 致谢

- [Anthropic](https://anthropic.com) - Claude Code 的设计灵感
- [Model Context Protocol](https://modelcontextprotocol.io/) - MCP 规范
- [FastMCP](https://github.com/jlowin/fastmcp) - FastMCP Python 库

---

## English Version

### 📖 Background

Current challenges in AI Agent development:

- **MCP ecosystem is thriving** - More tools and services provide AI integration through MCP
- **Skills plugin system becomes mainstream** - Extensible skill systems make Agents more flexible
- **Claude Code leads the trend** - Anthropic's official CLI demonstrates excellent Agent design
- **Existing frameworks are complex** - LangChain, AutoGPT have steep learning curves

**This project solves these pain points.**

We provide a **simple, transparent, understandable** Agent framework:
- 🔍 Understand Claude Code's implementation principles
- 🛠️ Quickly build customizable Agents
- 🔌 Seamlessly integrate MCP servers and Skills
- 🔐 Comprehensive permission control system
- 📚 Learn Agent system best practices

### 🎯 Core Features

| Feature | Description | Status |
|---------|-------------|--------|
| 🖥️ **Bash Execution** | Cross-platform CLI with timeout control | ✅ |
| 📁 **File Operations** | Read/Write/Edit/Glob/Grep | ✅ |
| 🤔 **ReAct Reasoning** | Thought-Action-Observation loop | ✅ |
| 🔌 **MCP Integration** | Auto-discover and connect servers | ✅ |
| 🛠️ **Skills System** | Zero-config Markdown skills loading | ✅ |
| 🔐 **Permission Control** | ask/auto modes with session caching | ✅ |
| 💾 **Context Management** | Smart compression for long conversations | ✅ |

### 🏗️ Technical Implementation

#### 1️⃣ Bash Executor

**Core File**: [agent/tools/bash_tool.py](agent/tools/bash_tool.py:1)

**Cross-Platform Support**:
- Windows: Auto-detect Git Bash → WSL → cmd
- Linux/Mac: Standard bash

**Safety Mechanisms**:
- Timeout control (default 300s)
- Output length limit (50K chars, aligned with Claude Code)
- stdout/stderr separation

---

#### 2️⃣ File Operations

**Core Files**: [agent/tools/](agent/tools/)

**Main Features**:

| Tool | Function | Features |
|------|----------|----------|
| **Read** | Read files | Line numbers, offset/limit, auto-encoding |
| **Write** | Write files | Atomic writes (temp file → replace) |
| **Edit** | Precise replace | Uniqueness validation, replace_all support |
| **Glob** | File matching | Supports `**/*.py` patterns |
| **Grep** | Content search | Regex search, context display |

**Safety**: Atomic writes, encoding detection, uniqueness validation

---

#### 3️⃣ ReAct Reasoning Loop

**Core File**: [agent/core/main.py](agent/core/main.py:79)

**Execution Flow**:

```
User: "Analyze project structure"
    ↓
Turn 1: Think + Tool Call
- Thought: "Need to list Python files"
- Action: glob("**/*.py")
- Observation: [10 files found]
    ↓
Turn 2: Think + Tool Call
- Thought: "Need to read main modules"
- Action: read("agent/core/main.py")
- Observation: [file content]
    ↓
Turn 3: Final Answer
- No tool calls
- Answer: "Project structure analysis..."
```

**Key Features**:
- Multi-turn tool calls (max 50 turns)
- Auto-loop until completion
- Prevent infinite loops (max turns limit)
- Retry mechanism (user can add extra instructions)

---

#### 4️⃣ MCP Auto-Integration

**Core Files**: [agent/tools/mcp_manager.py](agent/tools/mcp_manager.py:1), [agent/discovery/mcp_scanner.py](agent/discovery/mcp_scanner.py:1)

**Auto-Discovery Process**:

```
mcp-servers/
├── filesystem/ (package.json) → Node.js server
├── weather-api/ (pyproject.toml) → Python server
└── custom-tool/ (mcp.config.json) → Custom config

    ↓ Scan

Auto-config → Connect Servers → Get Tool List
```

**Detection Priority**: mcp.config.json > package.json > pyproject.toml > executable

**Tool Naming**: `mcp__<server>__<tool>` (e.g., `mcp__filesystem__read_file`)

**Key Features**:
- ✅ Zero-config: Just place in directory
- ✅ Multiple formats: Node.js/Python/executable support
- ✅ FastMCP-based: Async calls, excellent performance
- ✅ Unified interface: Same invocation method for all tools

---

#### 5️⃣ Skills System

**Core File**: [agent/core/tool_loader.py](agent/core/tool_loader.py:88)

**Markdown Skills Format**:

```markdown
---
name: python-expert
description: Python expert providing best practices
---

# Python Expert Skill
You are a Python expert...
```

**How It Works**:
1. Scan all `.md` files in `skills/`
2. Parse YAML Frontmatter for `name` and `description`
3. Inject full content into AI context
4. Auto-generate tool definition: `skill__<name>`

**Key Features**:
- ✅ Zero-config: Create `.md` file, auto-load
- ✅ Markdown format: Easy to write and maintain
- ✅ Full content injection: Entire doc as context
- ✅ Recursive scan: Supports nested directories

---

#### 6️⃣ Permission Control System ⭐

**Core File**: [agent/core/permission_manager.py](agent/core/permission_manager.py:1)

**Core innovation** providing comprehensive permission control.

**Two Permission Modes**:

| Mode | Description | Use Case |
|------|-------------|----------|
| **ask** | Ask before editing, auto-allow views | Default, safe |
| **auto** | Auto-allow all operations | Trusted env, rapid dev |

**Permission Check Flow**:

```
Tool Call Request
    ↓
1. Check Session Cache
   - Whitelist? → Allow
   - Blacklist? → Deny
    ↓
2. Check Deny Rules
   - Match? → Deny
    ↓
3. Check Mode
   - Auto? → Allow
    ↓
4. Check Allow Rules
   - Match? → Allow
    ↓
5. Check Ask Rules
   - Match? → Ask User
    ↓
6. Default Behavior
   - View tools → Allow
   - Edit tools → Ask
```

**Rule Configuration** (`agent/core/permissions.json`):

```json
{
  "mode": "ask",
  "permissions": {
    "deny": ["bash:rm -rf /*", "bash:sudo *"],
    "allow": ["read", "glob", "grep", "bash:git *"],
    "ask": ["write", "edit", "bash"]
  }
}
```

**User Interaction**:

```
⚠️  Permission Request
Tool: bash
Command: git push origin main
Risk: 🟡 Medium

[A] Allow once
[Y] Always allow (this session)
[N] Deny
[D] Always deny (this session)
[E] Retry with extra instruction
```

**Key Features**:
- ✅ **Three-layer protection**: deny > allow > ask
- ✅ **Session caching**: Avoid repeated prompts
- ✅ **Glob patterns**: Flexible matching (`bash:rm *`, `write:*.py`)
- ✅ **Risk assessment**: Auto-assess operation risk (high/medium/low)
- ✅ **Retry mechanism**: User can add extra instructions
- ✅ **Configurable**: Easy rule configuration via JSON

---

#### 7️⃣ Context Management

**Core File**: [agent/core/main.py](agent/core/main.py:59)

**Token Budget**:

```
Total: 70,000 tokens
├── System Prompt: ~500 tokens
├── Tools: ~5,000 tokens
└── History: ~64,500 tokens available
```

**Smart Compression**:

```
Current: 150 messages, 45,000 tokens
    ↓
Compression triggered
    ↓
Keep recent 10 turns (full)
Old messages → LLM generates structured summary
    ↓
Structured summary with 6 dimensions:
1. task_timeline - Causal steps
2. skill_deltas - Key tool calls
3. important_files - File list
4. current_state - Current status
5. error_memory - Error lessons
6. critical_user_intents - Key intents
    ↓
After: 1 summary + 10 recent messages, 8,000 tokens
Compression ratio: 82%
```

**Key Features**:
- ✅ Auto-monitor token usage
- ✅ Structured summary (preserve key info)
- ✅ Keep recent conversations
- ✅ Causal chain integrity

---

### 📁 Project Structure

```
skills-mcp-beta/
├── agent/core/          # Core modules
├── agent/tools/         # Built-in tools
├── agent/discovery/     # Auto-discovery
├── mcp-servers/         # MCP servers directory
├── skills/              # Skills directory
└── workspace/           # Workspace
```

### 🚀 Quick Start

```bash
# 1. Install
git clone <your-repo-url>
cd skills-mcp-beta
pip install -r requirements.txt

# 2. Configure API key in agent/core/llm.py

# 3. Run
python agent/core/main.py
```

### 📦 Add Your Tools

**Add MCP Server**:
```bash
cd mcp-servers
git clone https://github.com/your/mcp-server.git
```

**Add Skill**:
```bash
mkdir -p skills/my-skill
cat > skills/my-skill/skill.md << EOF
---
name: my-skill
description: My custom skill
---
# Skill content...
EOF
```

### 🧪 Testing

```bash
python workspace/test_permissions.py  # Test permissions
python workspace/test_mcp.py          # Test MCP
python workspace/test_filesystem.py   # Test file ops
```

### 📚 Learning Path

1. **Beginner**: Run `python agent/core/main.py`
2. **Intermediate**: Read [agent/core/main.py](agent/core/main.py:1)
3. **Advanced**: Read [agent/core/permission_manager.py](agent/core/permission_manager.py:1)
4. **Practice**: Create your own Skills and MCP servers

### 🤝 Contributing

Pull Requests and Issues welcome!

### 📄 License

MIT License

### 🙏 Acknowledgments

- [Anthropic](https://anthropic.com) - Claude Code inspiration
- [Model Context Protocol](https://modelcontextprotocol.io/) - MCP specification
- [FastMCP](https://github.com/jlowin/fastmcp) - FastMCP Python library

---

**Star ⭐ this repo if you find it useful!**
