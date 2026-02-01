# Workspace 目录

这个目录包含测试脚本、演示代码和文档。

## 📁 目录结构

```
workspace/
├── generated/                      # Agent 生成的代码
├── temp/                          # 临时文件
├── test_*.py                      # 测试脚本
├── demo_*.py                      # 演示脚本
└── *.md                           # 文档
```

## 🧪 测试脚本

### [test_mcp.py](test_mcp.py)
**功能**: 完整的 MCP 系统测试
- 测试 MCP 扫描器
- 测试 MCP 管理器
- 测试集成

**运行**:
```bash
python workspace/test_mcp.py
```

---

### [test_filesystem.py](test_filesystem.py)
**功能**: 测试 Filesystem MCP Server
- 验证连接状态
- 查看可用工具
- 测试文件系统操作

**运行**:
```bash
python workspace/test_filesystem.py
```

---

## 🎬 演示脚本

### [demo_agent_traverse.py](demo_agent_traverse.py) ⭐ 推荐
**功能**: 完整的 Agent + LLM + MCP 演示
- ✅ 零配置自动发现 MCP servers
- ✅ LLM 使用 function calling
- ✅ 动态获取工具列表
- ✅ 遍历项目结构

**运行**:
```bash
python workspace/demo_agent_traverse.py
```

---

### [demo_agent_use_mcp.py](demo_agent_use_mcp.py)
**功能**: 展示 3 种使用 MCP 的方式
1. 直接调用 MCP 工具
2. LLM 决定使用工具
3. Agent Loop（ReAct 模式）

**运行**:
```bash
python workspace/demo_agent_use_mcp.py
```

---

### [demo_traverse_project.py](demo_traverse_project.py)
**功能**: 手动调用 MCP 遍历项目
- 展示工具调用细节
- 深入遍历关键目录
- 结果解析示例

**运行**:
```bash
python workspace/demo_traverse_project.py
```

---

## 📖 文档

### [QUICKSTART.md](QUICKSTART.md)
5分钟快速开始指南

### [部署指南.md](部署指南.md)
超简单部署说明（零基础友好）

---

## 🚀 快速开始

### 1. 安装依赖
```bash
pip install -r ../requirements.txt
```

### 2. 添加 MCP Server
```bash
cd ../mcp-servers
# 参考 mcp-servers/README.md
```

### 3. 运行推荐演示
```bash
python workspace/demo_agent_traverse.py
```

---

## 💡 使用建议

**入门**:
1. 先运行 `test_mcp.py` 确保系统正常
2. 再运行 `demo_agent_traverse.py` 看完整流程

**开发**:
1. 参考 `demo_agent_use_mcp.py` 了解不同用法
2. 参考 `demo_traverse_project.py` 了解工具调用细节

**部署**:
1. 查看 `部署指南.md`
2. 查看 `QUICKSTART.md`

---

## 📂 Generated & Temp 目录

### generated/
存放 Agent 生成的代码：
- Agent 自动生成的脚本
- 动态创建的工具
- 实验性代码

### temp/
存放临时文件：
- 执行过程中的临时数据
- 日志文件
- 缓存文件

---

## ⚠️ 注意事项

1. **路径引用**: 所有脚本已配置正确的路径，可以直接在 workspace 目录运行
2. **依赖检查**: 确保已安装 `mcp-use` 等依赖
3. **MCP Servers**: 确保至少添加了一个 MCP server

---

## 🔧 故障排除

### 问题 1: ImportError
```bash
pip install mcp-use
```

### 问题 2: 找不到 MCP servers
```bash
cd ../mcp-servers
# 添加至少一个 MCP server
```

### 问题 3: LLM 调用失败
检查 `agent/core/llm.py` 中的 API key 和 base_url

---

## 📚 更多资源

- 项目主 README: [../README.md](../README.md)
- MCP Servers 文档: [../mcp-servers/README.md](../mcp-servers/README.md)
- MCP 官方文档: https://modelcontextprotocol.io/
