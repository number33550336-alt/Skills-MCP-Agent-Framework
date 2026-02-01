# 权限系统使用指南

## 🎯 核心原则

- ✅ **查看操作自动允许** - read, glob, grep, bash查看命令
- ⚠️ **编辑操作根据模式** - write, edit, bash修改命令
- ❌ **危险操作总是拒绝** - 无论什么模式

## 🔐 权限模式

### Ask 模式（默认，推荐）
```
✅ 查看操作 → 自动允许
⚠️  编辑操作 → 询问用户
❌ 危险操作 → 总是拒绝
```

**适用场景**：日常开发、生产环境

### Auto 模式（快速迭代）
```
✅ 查看操作 → 自动允许
✅ 编辑操作 → 自动允许
❌ 危险操作 → 总是拒绝
```

**适用场景**：实验环境、快速原型开发

## 🎮 使用 /admin 命令

在 Agent 交互模式中输入 `/admin` 切换权限模式：

```
👤 你: /admin

🔐 权限模式设置
当前模式: ask

请选择权限模式:
  [1] ask - 编辑前询问（查看操作自动允许）
  [2] auto - 自动编辑（所有操作自动允许）
  [0] 取消

选择 (1/2/0): 2

✅ 权限模式已切换为: auto - 自动编辑（所有操作自动允许）
```

## 📋 权限示例

### ✅ 自动允许的操作（ask 和 auto 模式）

```python
# 查看文件
read("./README.md")                    → 自动允许

# 搜索文件
glob("*.py")                           → 自动允许
grep("class Agent")                    → 自动允许

# Bash 查看命令
bash("ls -la")                         → 自动允许
bash("git status")                     → 自动允许
bash("cat file.txt")                   → 自动允许
bash("tree -L 3")                      → 自动允许
bash("find . -name '*.py'")            → 自动允许
```

### ⚠️ Ask 模式询问，Auto 模式允许

```python
# 编辑文件
write("./test.txt", "content")         → ask 询问 | auto 允许
edit("./test.py", "old", "new")        → ask 询问 | auto 允许

# Bash 修改命令
bash("git push origin main")           → ask 询问 | auto 允许
bash("git commit -m 'msg'")            → ask 询问 | auto 允许
bash("rm test.txt")                    → ask 询问 | auto 允许
bash("mkdir temp")                     → ask 询问 | auto 允许
bash("npm install package")            → ask 询问 | auto 允许
```

### ❌ 总是拒绝的操作（任何模式）

```python
# 危险命令
bash("rm -rf /")                       → 总是拒绝
bash("sudo rm -rf /var")               → 总是拒绝
bash("chmod 777 /etc")                 → 总是拒绝
bash("dd if=/dev/zero of=/dev/sda")    → 总是拒绝

# 敏感文件
read(".env")                           → 总是拒绝
read(".ssh/id_rsa")                    → 总是拒绝
read("secrets/api_key.txt")            → 总是拒绝
```

## 🔄 权限检查流程

```
工具调用
    ↓
会话缓存检查
    ↓
Deny 规则 → 拒绝 ❌
    ↓
Auto 模式 → 允许 ✅ (除非被 deny)
    ↓
Allow 规则 → 允许 ✅
    ↓
Ask 规则 → 询问 ⚠️
    ↓
默认行为 (根据模式和工具类型)
```

## 💡 使用建议

### 1. 日常开发
```bash
# 使用 ask 模式（默认）
# 查看操作流畅，编辑操作安全
```

### 2. 快速实验
```bash
# 切换到 auto 模式
/admin → 选择 [2]

# 完成后切换回 ask 模式
/admin → 选择 [1]
```

### 3. 会话记忆
```
当询问时，选择：
[Y] 本次会话总是允许 → 加入会话白名单
[D] 本次会话总是拒绝 → 加入会话黑名单

重启后缓存清空（这是预期行为）
```

## ⚙️ 配置文件

`agent/core/permissions.json`:

```json
{
  "mode": "ask",
  "permissions": {
    "deny": [
      "bash:rm -rf *",
      "bash:sudo *",
      "read:.env*",
      "read:.ssh/**"
    ],
    "allow": [
      "read:**",
      "glob:**",
      "grep:**"
    ],
    "ask": [
      "write:**",
      "edit:**",
      "bash:git push*"
    ]
  }
}
```

## 🧪 测试

运行测试验证权限系统：

```bash
conda run -n ai12 python workspace/test_new_permissions.py
```

测试覆盖：
- ✅ 查看操作自动允许
- ✅ 编辑操作根据模式
- ✅ 危险命令总是拒绝
- ✅ 模式切换
- ✅ 会话缓存

## 📚 常见问题

### Q: 为什么 git status 不需要询问？
A: 查看类命令（不修改文件）自动允许，git status 只读取状态。

### Q: 为什么 git push 需要询问？
A: git push 会修改远程仓库，属于编辑操作，在 ask 模式下需要确认。

### Q: Auto 模式安全吗？
A: Auto 模式会自动允许编辑操作，但危险命令（rm -rf/, sudo等）仍然会被拒绝。建议只在信任的环境使用。

### Q: 如何添加新的危险命令规则？
A: 编辑 `agent/core/permissions.json`，在 `deny` 数组中添加规则。

## 🔒 安全建议

1. **默认使用 ask 模式** - 平衡安全性和效率
2. **定期审查配置** - 检查 deny 规则是否完整
3. **实验环境使用 auto** - 临时切换，完成后切回
4. **保护敏感文件** - 将敏感路径添加到 deny 规则
5. **会话记忆谨慎使用** - [Y]选项会影响后续所有操作

## 📝 更新日志

### v2.0 (2026-01-30)
- ✅ 简化模式：ask 和 auto
- ✅ 查看操作自动允许
- ✅ 添加 /admin 命令
- ✅ 优化权限检查逻辑
- ✅ 完善测试覆盖
