# JSON 解析错误修复指南

## 🔴 错误说明

你遇到的错误：
```
JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
```

### 原因
LLM（glm-4-7-251222）返回的工具调用参数格式不正确：
- 可能使用了单引号而不是双引号
- 可能返回了空内容或格式错误的 JSON
- 某些模型的 function calling 实现可能不够标准

## ✅ 已修复

我已经在 [agent/core/main.py](../agent/core/main.py) 中添加了以下修复：

### 1. **错误处理和自动修复**（第 107-135 行）
```python
try:
    arguments = json.loads(raw_arguments)
except json.JSONDecodeError:
    # 尝试修复常见问题（单引号 -> 双引号）
    fixed_args = raw_arguments.replace("'", '"')
    arguments = json.loads(fixed_args)
```

### 2. **调试信息输出**
- 显示原始参数内容
- 显示解析状态
- 在失败时显示完整错误信息

### 3. **调试模式**（第 89-104 行）
设置环境变量启用详细调试：
```bash
# Windows
set DEBUG_AGENT=1
python agent/core/main.py

# Linux/Mac
DEBUG_AGENT=1 python agent/core/main.py
```

启用后会保存 LLM 响应到：`workspace/temp/last_llm_response.json`

## 🎯 使用方法

### 正常使用
直接运行，错误会被自动处理：
```bash
python agent/core/main.py
```

### 调试模式
如果仍然有问题，启用调试模式查看详细信息：
```bash
cd d:\files\demo\skills-mcp-beta
set DEBUG_AGENT=1
D:\Anaconda\envs\ai12\python.exe agent/core/main.py
```

然后查看 `workspace/temp/last_llm_response.json` 了解 LLM 返回的实际内容。

## 🔧 可能的额外修复

如果问题持续存在，可以尝试：

### 1. 更换模型
编辑 [agent/core/llm.py](../agent/core/llm.py)，使用更好的模型：

```python
class LLMClient:
    def __init__(self, model_name='deepseek-v3-2-251201'):  # 或其他模型
        # ...
```

可选模型（从注释中）：
- `doubao-seed-1-8-251228`
- `deepseek-v3-2-251201`
- `glm-4-7-251222`（当前使用）

### 2. 添加重试逻辑
如果某个模型偶尔返回错误格式，可以添加重试机制。

### 3. 使用 Prompt 优化
在系统提示中强调 JSON 格式要求：
```python
self.system_prompt = """你是一个智能助手，可以使用工具完成任务。

重要：调用工具时，参数必须是标准 JSON 格式，使用双引号。

请逐步思考并使用工具。"""
```

## 📝 测试修复

重新运行你的查询：
```bash
python agent/core/main.py
```

然后输入：
```
调用mcp，查一下mcp-use最新的更新内容
```

现在应该会看到：
- ✅ 原始参数内容（用于调试）
- ✅ 如果格式错误，会尝试自动修复
- ✅ 如果无法修复，会使用空参数并继续（而不是崩溃）

## 🐛 如果还有问题

1. **查看调试输出**：
   - 原始参数显示了什么？
   - 是否是完全空的？
   - 是否有奇怪的字符？

2. **检查 MCP 工具**：
   ```bash
   python workspace/test_tool_loader.py
   ```
   确保 MCP 工具已正确加载

3. **尝试其他命令**：
   测试内置工具是否正常：
   ```
   列出当前目录的所有 Python 文件
   ```

4. **查看 LLM 响应**：
   ```bash
   set DEBUG_AGENT=1
   # 运行后查看 workspace/temp/last_llm_response.json
   ```

## 💡 预防措施

为了避免类似问题：
1. 使用经过充分测试的 LLM 模型
2. 在生产环境中启用错误处理和重试
3. 定期测试工具调用功能
4. 保持调试日志以便排查问题
