# 权限系统使用文档

## 概述

权限系统用于控制 Agent 使用工具的权限，防止危险操作，提供安全保障。

## 架构

```
权限检查流程：
1. 会话缓存检查 (session_allowed/session_denied)
2. Deny 规则检查 (最高优先级)
3. Allow 规则检查
4. Ask 规则检查
5. 默认权限 (根据 mode 和工具类型)
```

## 配置文件

位置: `agent/core/permissions.json`

### 权限模式

- **default** (推荐): 只读自动允许，写操作询问
- **permissive**: 信任规则，未匹配才询问

### 配置示例

```json
{
  "mode": "default",
  "permissions": {
    "deny": [
      "bash:rm -rf *",
      "bash:sudo *",
      "read:.env"
    ],
    "allow": [
      "read:./src/**",
      "bash:git status"
    ],
    "ask": [
      "write:**",
      "bash:git push*"
    ]
  }
}
```

## 规则语法

### 基本格式

- `tool` - 匹配整个工具
- `tool:pattern` - 匹配工具 + 参数模式

### Glob 模式

| 模式 | 说明 | 示例 |
|------|------|------|
| `*` | 匹配任意字符 | `git *` 匹配 `git push` |
| `**` | 匹配任意路径 | `./src/**` 匹配所有子目录 |
| `?` | 匹配单个字符 | `file?.txt` |

### 常用规则示例

```json
{
  "permissions": {
    "deny": [
      // 危险命令
      "bash:rm -rf *",
      "bash:sudo *",

      // 敏感文件
      "read:.env*",
      "read:**/secrets/**"
    ],

    "allow": [
      // 安全读取
      "read:./src/**",
      "read:./workspace/**",

      // 安全命令
      "bash:git status",
      "bash:git diff*",
      "bash:ls*"
    ],

    "ask": [
      // 需要确认的操作
      "write:**",
      "edit:**",
      "bash:git push*"
    ]
  }
}
```

## 使用方法

### 1. 启用权限系统

```python
from agent.core.tool_loader import ToolLoader

# 启用权限（默认）
loader = ToolLoader(enable_permissions=True)

# 禁用权限（测试用）
loader = ToolLoader(enable_permissions=False)
```

### 2. 切换权限模式

```python
from agent.core.permission_manager import PermissionManager

pm = PermissionManager()

# 切换到 permissive 模式
pm.set_mode("permissive")

# 切换回 default 模式
pm.set_mode("default")
```

### 3. 会话缓存

用户选择"本次会话总是允许/拒绝"时，决定会存储在内存中：

```python
# 清除会话缓存
pm.clear_session_cache()
```

## 用户交互

当需要询问用户时，会显示：

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠️  权限请求
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
工具: bash
命令: git push origin main
风险: 🟡 中等
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[A] 允许一次
[Y] 本次会话总是允许
[N] 拒绝
[D] 本次会话总是拒绝
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
选择:
```

## 风险等级

系统会自动判断操作的风险等级：

- 🟢 **低风险**: read, glob, grep, git status
- 🟡 **中等风险**: write, edit, git push
- 🔴 **高风险**: rm -rf, sudo, 格式化命令

## 测试

运行测试套件：

```bash
conda run -n ai12 python workspace/test_permissions.py
```

测试覆盖：
- ✅ 基础权限检查（allow/deny/ask）
- ✅ 会话缓存功能
- ✅ 权限模式切换
- ✅ Glob 模式匹配

## 安全建议

### 推荐配置

1. **敏感文件保护**
   ```json
   "deny": [
     "read:.env*",
     "read:**/.ssh/**",
     "read:**/.aws/**"
   ]
   ```

2. **危险命令拦截**
   ```json
   "deny": [
     "bash:rm -rf *",
     "bash:sudo *",
     "bash:chmod 777 *"
   ]
   ```

3. **写操作确认**
   ```json
   "ask": [
     "write:**",
     "edit:**"
   ]
   ```

### 最佳实践

1. 使用 **default** 模式作为默认
2. 定期审查 `permissions.json` 配置
3. 重要操作使用 **ask** 规则
4. 危险命令使用 **deny** 规则
5. 常用安全操作使用 **allow** 规则

## 文件结构

```
agent/core/
├── permissions.json          # 配置文件
├── permission_manager.py     # 权限管理器
└── tool_loader.py           # 集成权限检查
```

## API 参考

### PermissionManager

```python
class PermissionManager:
    def check_permission(tool: str, args: dict, mode: str) -> str:
        """检查权限，返回 allow/deny/ask"""

    def ask_user(tool: str, args: dict) -> bool:
        """询问用户，返回 True/False"""

    def set_mode(mode: str):
        """设置权限模式"""

    def clear_session_cache():
        """清除会话缓存"""
```

### ToolLoader

```python
class ToolLoader:
    def __init__(enable_permissions: bool = True):
        """初始化，可选是否启用权限"""

    def execute_tool(tool_name: str, arguments: dict) -> Any:
        """执行工具（内置权限检查）"""
```

## 故障排除

### 问题：权限检查失败

**解决**: 检查 `permissions.json` 是否存在且格式正确

### 问题：规则不生效

**解决**:
1. 检查规则语法是否正确
2. 确认规则优先级（deny > allow > ask）
3. 检查 glob 模式是否匹配

### 问题：会话缓存不工作

**解决**:
1. 确认是否选择了 Y/D 选项
2. 检查签名生成是否一致
3. 重启后缓存会清空（这是预期行为）

## 更新日志

### v1.0 (2026-01-30)
- ✅ 初始版本
- ✅ 支持 default 和 permissive 模式
- ✅ 完整的 glob 模式匹配
- ✅ 会话级缓存
- ✅ 风险等级自动判断
- ✅ 用户交互界面
