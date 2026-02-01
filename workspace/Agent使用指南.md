# Agent 使用指南

## 📋 你的三个需求 - 已全部实现 ✅

### ✅ 需求 1: 解释文件作用

**已创建：** [架构说明.md](架构说明.md)

**核心文件说明：**

| 文件 | 作用 | 何时使用 |
|------|------|---------|
| `mcp_scanner.py` | 扫描和识别 MCP servers | 启动时自动 |
| `mcp_manager.py` | 管理 MCP 连接和调用 | 运行时 |
| `mcp_wrapper.py` | 异步转同步（备用） | 备用 |
| `bash_tool.py` | 执行命令 | 需要时 |
| `tool_loader.py` | 自动加载所有工具 | **新增** ✅ |
| `main.py` | Agent 主编排 | **新增** ✅ |

---

### ✅ 需求 2: 自动加载工具

**已创建：** `agent/core/tool_loader.py`

**功能：**
```python
from agent.core.tool_loader import ToolLoader

# 自动加载所有工具
loader = ToolLoader()
tools = loader.load_all()  # 自动加载：MCP + Skills + Bash

# 自动识别：
# - mcp-servers/ 下的所有 MCP servers
# - skills/ 下的所有 .md skills
# - 内置的 Bash Tool
```

**特点：**
- ✅ 零配置：新增工具自动识别
- ✅ 统一接口：所有工具格式统一
- ✅ 自动执行：智能路由到对应执行器

---

### ✅ 需求 3: Agent 编排 + JSON 上下文

**已创建：** `agent/core/main.py`

**功能：**
1. **自动加载工具**（用 tool_loader）
2. **多轮对话**（支持多次工具调用）
3. **JSON 上下文**（对话历史 + 工具调用 + 结果）
4. **Skills 延迟加载**（只在需要时读全文）

**使用方式：**
```python
from agent.core.main import Agent

# 创建 Agent
agent = Agent()

# 运行任务
response = agent.run("列出 Python 文件")

# 获取 JSON 上下文
context = agent.get_context_json()

# 保存上下文
agent.save_context("context.json")
```

---

## 🚀 快速开始

### 1. 测试工具加载

```bash
python agent/core/tool_loader.py
```

**输出示例：**
```
🔧 开始加载工具...

📦 加载 MCP 工具...
   ✅ MCP 工具: 8 个

📚 加载 Skills...
   ✅ skill-creator
   📊 Skills: 1 个

⚙️  加载内置工具...
   ✅ Bash Tool

✅ 加载完成，共 9 个工具
```

---

### 2. 运行 Agent（简单模式）

```bash
python agent/core/main.py
```

**会执行：**
- 自动加载所有工具
- 执行预设任务
- 显示结果和上下文

---

### 3. 运行 Agent（交互模式）

```bash
python agent/core/main.py interactive
```

**交互命令：**
- 输入任务：Agent 自动调用工具
- `quit` - 退出
- `reset` - 重置对话
- `context` - 查看 JSON 上下文

---

### 4. 完整测试

```bash
python workspace/测试完整agent.py
```

**测试内容：**
- ✅ 工具加载器
- ✅ Agent 简单任务
- ✅ 上下文管理

---

## 📚 Skills 格式说明

### Skills 文件格式

**位置：** `skills/<skill-name>/SKILL.md`

**格式：**
```markdown
---
name: skill-creator
description: Guide for creating effective skills
---

# Skill 内容

详细的知识、指南、流程...
```

### 工作原理

1. **扫描时：** 只读取 frontmatter（`---` 之间的部分）
   ```yaml
   name: skill-creator
   description: Guide for creating...
   ```

2. **生成工具定义：**
   ```python
   {
     "name": "skill__skill_creator",
     "description": "Guide for creating...",
     "parameters": {"query": "..."}
   }
   ```

3. **LLM 决定调用时：** 才读取完整内容
   ```python
   # 只有 LLM 调用 skill__skill_creator 时
   # 才读取完整的 SKILL.md 内容
   ```

4. **返回全文给 LLM**

---

## 📊 JSON 上下文格式

```json
{
  "system_prompt": "你是一个智能助手...",
  "available_tools": 9,
  "history": [
    {
      "role": "user",
      "content": "列出 Python 文件"
    },
    {
      "role": "assistant",
      "tool_calls": [
        {
          "id": "call_123",
          "function": {
            "name": "bash",
            "arguments": "{\"command\":\"ls *.py\"}"
          }
        }
      ]
    },
    {
      "role": "tool",
      "tool_call_id": "call_123",
      "content": "{\"success\":true,\"stdout\":\"...\"}"
    },
    {
      "role": "assistant",
      "content": "找到以下 Python 文件：..."
    }
  ]
}
```

**包含内容：**
- ✅ 系统提示
- ✅ 可用工具数
- ✅ 完整对话历史
- ✅ 工具调用参数
- ✅ 工具执行结果
- ✅ Agent 响应

---

## 🔧 工具类型

### 1. MCP 工具

**格式：** `mcp__<server>__<tool>`

**示例：**
```python
tool_name = "mcp__filesystem__read_file"
arguments = {"path": "README.md"}
```

**自动识别：**
- Node.js 项目（package.json）
- Python 项目（pyproject.toml）
- 自定义配置（mcp.config.json）

---

### 2. Skills 工具

**格式：** `skill__<skill_name>`

**示例：**
```python
tool_name = "skill__skill_creator"
arguments = {"query": "如何创建 skill？"}
```

**返回：** 完整 Skill 内容（Markdown）

**优化：**
- 列表时：只显示 description
- 调用时：才读取全文

---

### 3. 内置工具

**Bash Tool：**
```python
tool_name = "bash"
arguments = {"command": "ls -la"}
```

**自动检测：**
- Git Bash（Windows）
- WSL
- CMD（后备）
- Bash（Linux/Mac）

---

## 🎯 工作流程

```
用户输入
    ↓
Agent.run()
    ↓
[循环开始]
    ↓
LLM 分析（带所有工具定义）
    ↓
决定：工具调用 or 直接回答？
    ↓
如果工具调用：
    ├─ 解析工具名和参数
    ├─ tool_loader.execute_tool()
    ├─ 路由到对应执行器：
    │   ├─ MCP Manager（MCP 工具）
    │   ├─ Skill Executor（Skills）
    │   └─ Bash Tool（命令）
    ├─ 执行并获取结果
    ├─ 添加到对话历史
    └─ 继续循环（LLM 总结）
    ↓
如果直接回答：
    └─ 返回最终响应
    ↓
[循环结束]
    ↓
保存 JSON 上下文
```

---

## 📝 实际使用示例

### 示例 1: 文件操作

```python
agent = Agent()

# 任务
response = agent.run("读取 README.md 并总结内容")

# Agent 会：
# 1. 调用 mcp__filesystem__read_file
# 2. 读取文件内容
# 3. 总结并返回
```

### 示例 2: 命令执行

```python
response = agent.run("列出所有 Python 文件并统计行数")

# Agent 会：
# 1. 调用 bash 工具：ls *.py
# 2. 调用 bash 工具：wc -l *.py
# 3. 汇总结果
```

### 示例 3: 使用 Skill

```python
response = agent.run("我想创建一个新的 Skill，怎么做？")

# Agent 会：
# 1. 识别需要 skill-creator
# 2. 调用 skill__skill_creator
# 3. 读取完整 Skill 文档
# 4. 返回创建指南
```

### 示例 4: 多步骤任务

```python
response = agent.run("分析项目结构，列出所有文件，并生成报告")

# Agent 会：
# 1. bash: ls -la
# 2. bash: find . -type f
# 3. bash: wc -l **/*.py
# 4. 汇总生成报告
```

---

## 🎉 总结

### 已实现的功能

1. ✅ **自动工具加载**
   - MCP servers（自动扫描）
   - Skills（.md 格式）
   - 内置工具（Bash）

2. ✅ **智能 Agent 编排**
   - 多轮对话
   - 自动工具调用
   - 结果汇总

3. ✅ **JSON 上下文管理**
   - 完整对话历史
   - 工具调用记录
   - 可保存/加载

4. ✅ **Skills 延迟加载**
   - 列表时轻量
   - 调用时全文

---

### 使用流程

```bash
# 1. 测试工具加载
python agent/core/tool_loader.py

# 2. 测试 Agent
python workspace/测试完整agent.py

# 3. 交互使用
python agent/core/main.py interactive

# 4. 添加新工具
# - MCP: 放到 mcp-servers/
# - Skill: 放到 skills/
# - 重启即可，自动识别
```

---

**现在你的 Agent 系统完全可用了！** 🚀
