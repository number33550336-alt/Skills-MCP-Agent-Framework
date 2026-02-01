# 快速开始指南

## 📋 前置要求

- Python 3.8+
- Node.js (用于 Node.js MCP servers)
- Git

## 🚀 5分钟快速上手

### 步骤 1: 安装依赖

```bash
pip install -r requirements.txt
```

> ⚠️ 如果 `mcp-use` 还未发布，可能需要从源码安装：
> ```bash
> pip install git+https://github.com/mcp-use/mcp-use.git
> ```

### 步骤 2: 添加第一个 MCP Server

我们以文件系统 server 为例：

```bash
cd mcp-servers

# 方式 1: 从官方仓库克隆
git clone https://github.com/modelcontextprotocol/servers.git temp
cp -r temp/src/filesystem ./filesystem
rm -rf temp

# 方式 2: 或者直接使用 npx（无需下载）
# 创建一个配置文件
mkdir simple-fs
cat > simple-fs/mcp.config.json << EOF
{
  "name": "filesystem",
  "command": "npx",
  "args": ["-y", "@modelcontextprotocol/server-filesystem", "/tmp"],
  "description": "文件系统操作工具"
}
EOF
```

### 步骤 3: 运行测试

```bash
cd ..
python test_mcp.py
```

你应该看到类似输出：

```
🔍 扫描 MCP servers...
✅ 发现 MCP server: filesystem (nodejs)

🔌 连接 MCP servers...
  ✅ filesystem

✅ 成功连接 1/1 个 servers

📦 可用工具数: 5
```

### 步骤 4: 在代码中使用

创建 `demo.py`：

```python
from agent.tools.mcp_manager import MCPManager

# 初始化（自动发现和连接）
manager = MCPManager()

# 查看可用工具
tools = manager.get_all_tools()
print(f"可用工具: {len(tools)} 个\n")

for tool in tools:
    print(f"- {tool['function']['name']}")
    print(f"  {tool['function']['description']}\n")

# 调用工具示例
# result = manager.call_tool(
#     "mcp__filesystem__list_directory",
#     {"path": "/tmp"}
# )
# print(result)
```

运行：

```bash
python demo.py
```

## 🎯 添加更多 MCP Servers

### 推荐的 Servers

```bash
cd mcp-servers

# SQLite 数据库
git clone https://github.com/modelcontextprotocol/servers.git temp
cp -r temp/src/sqlite ./sqlite
rm -rf temp

# GitHub 集成
mkdir github
cat > github/mcp.config.json << EOF
{
  "name": "github",
  "command": "npx",
  "args": ["-y", "@modelcontextprotocol/server-github"],
  "env": {
    "GITHUB_TOKEN": "${GITHUB_TOKEN}"
  },
  "description": "GitHub API 集成"
}
EOF

# Google Drive
mkdir gdrive
cat > gdrive/mcp.config.json << EOF
{
  "name": "gdrive",
  "command": "npx",
  "args": ["-y", "@modelcontextprotocol/server-gdrive"],
  "description": "Google Drive 集成"
}
EOF
```

然后重新运行：

```bash
cd ..
python test_mcp.py
```

## 🔄 热重载

在程序运行时添加新 server：

```python
manager = MCPManager()

# ... 使用一段时间 ...

# 添加了新的 MCP server
manager.reload()  # 重新扫描和连接

# 获取更新后的工具列表
tools = manager.get_all_tools()
```

## 🐛 故障排除

### 问题 1: `ImportError: No module named 'mcp_use'`

**解决方案:**
```bash
pip install mcp-use
# 或
pip install git+https://github.com/mcp-use/mcp-use.git
```

### 问题 2: Server 未被识别

**检查项:**
1. 确认目录下有 `package.json` 或 `pyproject.toml`
2. 或者创建 `mcp.config.json`
3. 查看 `.auto-config.json` 确认扫描结果

**调试:**
```bash
python agent/discovery/mcp_scanner.py
```

### 问题 3: 连接失败

**可能原因:**
1. Node.js/Python 环境未安装
2. MCP server 依赖未安装
3. 环境变量未设置

**解决方案:**
```bash
# 检查 Node.js
node --version
npx --version

# 手动测试 server
cd mcp-servers/filesystem
npx -y @modelcontextprotocol/server-filesystem /tmp
```

## 📚 下一步

- 查看 [README.md](README.md) 了解完整架构
- 查看 [mcp-servers/README.md](mcp-servers/README.md) 了解更多配置选项
- 探索 [Awesome MCP Servers](https://github.com/punkpeye/awesome-mcp-servers)

## 💡 提示

1. **零配置扩展**: 只需 `git clone` MCP server 项目到 `mcp-servers/` 目录
2. **自动识别**: 系统会自动识别 Node.js、Python 和自定义 servers
3. **环境变量**: 在 `mcp.config.json` 中使用 `${VAR}` 引用环境变量
4. **禁用 server**: 在 `mcp.config.json` 中设置 `"enabled": false`

## 🎉 完成！

现在你已经成功设置了 MCP 集成系统！可以开始添加更多 servers 和构建你的 agent 了。
