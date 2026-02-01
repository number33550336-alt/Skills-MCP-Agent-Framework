"""
Agent 主编排 - 完整的对话式 Agent

功能：
- 自动加载所有工具（MCP + Skills + 内置）
- 多轮对话
- 工具调用
- 上下文管理（JSON 格式）
"""

# ============================================
# 路径处理 - 确保可以从任何位置运行
# ============================================
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# ============================================
# 导入模块
# ============================================
import json
from typing import List, Dict, Any

from agent.core.llm import LLMClient
from agent.core.tool_loader import ToolLoader


class Agent:
    """完整的对话式 Agent"""

    def __init__(self, max_turns: int = 50):
        """
        初始化 Agent

        Args:
            max_turns: 最大对话轮次
        """
        # 初始化组件
        self.llm = LLMClient()
        self.tool_loader = ToolLoader()
        self.max_turns = max_turns

        # 对话历史（JSON 格式）
        self.history: List[Dict[str, Any]] = []

        # 加载所有工具
        print("🤖 初始化 Agent...")
        self.tools = self.tool_loader.load_all()

        # 系统提示
        self.system_prompt = """你是一个智能助手，可以使用工具完成任务。

请逐步思考并使用工具。如果需要创造新的文件，除非需要存到特定路径，否则存到temp下的合适位置。"""

        # ========== 上下文压缩配置 ==========
        import tiktoken
        self.encoding = tiktoken.get_encoding("cl100k_base")

        self.max_context_tokens = 70000     # 总上下文限制
        self.keep_recent_turns = 10         # 保留最近 N 轮（user+assistant+tool 算一组）

        # 计算固定成本
        self.system_tokens = self._count_tokens(self.system_prompt)
        self.tools_tokens = self._count_tools_tokens()
        self.available_for_history = (
            self.max_context_tokens - self.system_tokens - self.tools_tokens
        )

        print(f"📊 上下文配置:")
        print(f"   - 总限制: {self.max_context_tokens:,} tokens")
        print(f"   - System: {self.system_tokens:,} tokens")
        print(f"   - Tools: {self.tools_tokens:,} tokens")
        print(f"   - History 可用: {self.available_for_history:,} tokens")

    def run(self, user_input: str) -> str:
        """
        运行 Agent（单轮对话）

        Args:
            user_input: 用户输入

        Returns:
            Agent 响应
        """
        # 检查是否需要压缩上下文
        if self._should_compress():
            self._compress_history()

        # 添加用户消息到历史
        self.history.append({
            "role": "user",
            "content": user_input
        })

        # 多轮工具调用
        for turn in range(self.max_turns):
            # 构建消息
            messages = self._build_messages()

            # 调用 LLM
            response = self.llm.generate_with_tools(
                messages=messages,
                tools=self.tools
            )

            message = response.choices[0].message

            # 调试：保存响应（可选）
            if hasattr(message, 'tool_calls') and message.tool_calls:
                import os
                debug_mode = os.environ.get('DEBUG_AGENT', '0') == '1'
                if debug_mode:
                    debug_file = Path("workspace/temp/last_llm_response.json")
                    debug_file.parent.mkdir(parents=True, exist_ok=True)
                    debug_data = {
                        "content": message.content,
                        "tool_calls": [
                            {
                                "name": tc.function.name,
                                "arguments_raw": tc.function.arguments
                            }
                            for tc in message.tool_calls
                        ]
                    }
                    debug_file.write_text(json.dumps(debug_data, ensure_ascii=False, indent=2), encoding='utf-8')

            # 检查是否有工具调用
            if message.tool_calls:
                # 添加 assistant 消息（带工具调用）
                self.history.append({
                    "role": "assistant",
                    "content": message.content,
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments
                            }
                        }
                        for tc in message.tool_calls
                    ]
                })

                # 执行所有工具
                for tool_call in message.tool_calls:
                    tool_name = tool_call.function.name

                    # 解析参数，添加错误处理
                    try:
                        # 打印原始参数用于调试
                        raw_arguments = tool_call.function.arguments
                        print(f"\n🔧 调用工具: {tool_name}")
                        print(f"   原始参数: {raw_arguments[:200] if len(raw_arguments) > 200 else raw_arguments}")

                        arguments = json.loads(raw_arguments)
                        print(f"   解析成功")
                    except json.JSONDecodeError as e:
                        print(f"   ❌ JSON 解析错误: {e}")
                        print(f"   原始内容: {raw_arguments}")
                        # 尝试修复常见问题
                        try:
                            # 尝试替换单引号为双引号
                            fixed_args = raw_arguments.replace("'", '"')
                            arguments = json.loads(fixed_args)
                            print(f"   ✅ 修复成功，使用修复后的参数")
                        except:
                            # 如果还是失败，使用空参数
                            print(f"   ⚠️  无法修复，使用空参数")
                            arguments = {}

                    # 执行工具
                    result = self.tool_loader.execute_tool(tool_name, arguments)

                    # ========== 检测重试请求（用户添加额外指令） ==========
                    if isinstance(result, dict) and "retry_with_context" in result:
                        extra_instruction = result["retry_with_context"]

                        print(f"💬 用户添加了额外指令: {extra_instruction}")
                        print(f"🔄 移除当前工具调用，让 AI 重新思考...\n")

                        # 移除刚添加的 assistant 消息（包含 tool_calls）
                        if self.history and self.history[-1]["role"] == "assistant":
                            self.history.pop()

                        # 将额外指令作为用户消息添加到历史
                        self.history.append({
                            "role": "user",
                            "content": f"[补充说明] {extra_instruction}"
                        })

                        # 跳出工具执行循环，继续外层循环让 LLM 重新思考
                        break

                    # 转换结果为字符串
                    if isinstance(result, dict):
                        result_str = json.dumps(result, ensure_ascii=False)
                    else:
                        result_str = str(result)

                    print(f"   结果: {result_str[:100]}...")

                    # 添加工具结果到历史
                    self.history.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result_str
                    })

                # 继续下一轮（LLM 总结结果）
                continue

            else:
                # 没有工具调用，返回最终响应
                self.history.append({
                    "role": "assistant",
                    "content": message.content
                })

                return message.content

        # 达到最大轮次
        return "抱歉，任务太复杂，已达到最大处理轮次。"

    def _build_messages(self) -> List[Dict[str, Any]]:
        """
        构建发送给 LLM 的消息列表

        Returns:
            消息列表
        """
        messages = [
            {"role": "system", "content": self.system_prompt}
        ]

        # 添加历史消息
        messages.extend(self.history)

        return messages

    def get_context_json(self) -> str:
        """
        获取完整上下文（JSON 格式）

        Returns:
            JSON 字符串
        """
        context = {
            "system_prompt": self.system_prompt,
            "available_tools": len(self.tools),
            "history": self.history
        }

        return json.dumps(context, ensure_ascii=False, indent=2)

    def save_context(self, filepath: str):
        """保存上下文到文件"""
        Path(filepath).write_text(self.get_context_json(), encoding='utf-8')
        print(f"💾 上下文已保存: {filepath}")

    def reset(self):
        """重置对话历史"""
        self.history = []
        print("🔄 对话已重置")

    # ============================================
    # 上下文压缩相关方法
    # ============================================

    def _count_tokens(self, text: str) -> int:
        """
        计算文本的 token 数

        Args:
            text: 文本内容

        Returns:
            token 数量
        """
        if not text:
            return 0
        return len(self.encoding.encode(text))

    def _count_tools_tokens(self) -> int:
        """
        计算 tools 的 token 数

        Returns:
            tools 的 token 数量
        """
        tools_json = json.dumps(self.tools)
        return self._count_tokens(tools_json)

    def _count_history_tokens(self) -> int:
        """
        计算 history 的 token 数

        Returns:
            history 的 token 数量
        """
        total = 0
        for msg in self.history:
            # 只计算 user, assistant, tool 的 content
            if msg.get("role") in ["user", "assistant", "tool"]:
                content = msg.get("content", "")
                if content:
                    total += self._count_tokens(content)

                # 如果 assistant 有 tool_calls，也计算
                if msg.get("tool_calls"):
                    tool_calls_json = json.dumps(msg["tool_calls"])
                    total += self._count_tokens(tool_calls_json)

        return total

    def _should_compress(self) -> bool:
        """
        检查是否需要压缩

        Returns:
            是否需要压缩
        """
        if len(self.history) <= self.keep_recent_turns:
            return False

        history_tokens = self._count_history_tokens()
        should_compress = history_tokens > self.available_for_history

        if should_compress:
            print(f"\n⚠️  上下文即将超限: {history_tokens:,} / {self.available_for_history:,} tokens")

        return should_compress

    def _compress_history(self):
        """压缩 history"""
        print("\n🗜️  开始压缩对话历史...")

        # 1. 分离旧对话和最近对话
        recent_history = self.history[-self.keep_recent_turns:]
        old_history = self.history[:-self.keep_recent_turns]

        if not old_history:
            print("⚠️  没有需要压缩的历史")
            return

        old_tokens = sum(
            self._count_tokens(msg.get("content", ""))
            for msg in old_history
            if msg.get("content")
        )

        print(f"   - 压缩前: {len(old_history)} 条消息, {old_tokens:,} tokens")

        # 2. 调用 LLM 生成压缩摘要（JSON）
        try:
            summary_json = self._generate_summary(old_history)

            # 3. JSON → Markdown
            summary_md = self._json_to_markdown(summary_json)

            summary_tokens = self._count_tokens(summary_md)

            # 4. 重组 history
            self.history = [
                {
                    "role": "user",
                    "content": summary_md
                }
            ] + recent_history

            compression_ratio = (1 - summary_tokens / old_tokens) * 100 if old_tokens > 0 else 0

            print(f"   - 压缩后: 1 条摘要, {summary_tokens:,} tokens")
            print(f"   - 压缩率: {compression_ratio:.1f}%")
            print(f"✅ 压缩完成，保留最近 {self.keep_recent_turns} 轮\n")

        except Exception as e:
            print(f"❌ 压缩失败: {e}")
            import traceback
            traceback.print_exc()

    def _generate_summary(self, old_history: List[Dict]) -> dict:
        """
        调用 LLM 生成压缩摘要

        Args:
            old_history: 需要压缩的历史消息

        Returns:
            压缩后的 JSON 摘要
        """
        # 构建摘要提示词
        summary_prompt = """# 任务：将对话历史压缩为结构化摘要

输出 JSON 格式，包含 6 个字段：

## 1. task_timeline（因果链步骤）
```json
[{
  "step": 1,
  "user_request": "用户请求简述",
  "action": "执行的操作",
  "result": "成功/失败",
  "key_output": "关键输出（文件路径/数据）",
  "note": "备注"
}]
```
- 只记录推进任务的关键步骤
- 保持因果链完整

## 2. skill_deltas（关键工具调用）
```json
[{
  "tool": "工具名",
  "action": "具体操作",
  "impact": "影响",
  "timestamp_relative": "第几轮"
}]
```
- ✅ 保留：write/edit/bash(非查询)/创建修改删除
- ❌ 废弃：ls/pwd/cat/read/git status

## 3. important_files（文件清单）
```json
[{
  "path": "/完整/路径/file.py",
  "tool": "write/edit/bash",
  "created_by": "对应步骤",
  "status": "created/modified/deleted"
}]
```
- 必须完整路径
- 省略临时文件

## 4. current_state（当前状态）
```json
{
  "just_finished": "刚完成什么",
  "interrupted_at": "被打断在做什么",
  "next_step": "下一步做什么",
  "waiting_for": "等待用户什么"
}
```

## 5. error_memory（错误记忆）
```json
[{
  "error": "错误信息",
  "context": "什么操作导致",
  "correction": "如何纠正",
  "success": "纠正后结果",
  "lesson": "教训（具体规则）"
}]
```
- 只记录有价值的错误

## 6. critical_user_intents（关键意图）
```json
[{
  "turn": 3,
  "intent": "核心意图",
  "reason": "为什么重要"
}]
```
- 只保留需求变更、新增要求、特定偏好等转折点

---

## 压缩原则
1. 去重合并：相同操作合并为一条
2. 保持因果：删除无因果的中间步骤
3. 具体化：必须有具体文件名/路径/值
4. 面向恢复：确保能继续对话

请基于以下对话历史生成摘要，直接输出 JSON，不要有任何其他文字：

"""

        # 添加历史记录
        history_text = json.dumps(old_history, ensure_ascii=False, indent=2)
        full_prompt = summary_prompt + "\n" + history_text

        # 调用 LLM
        print("   - 正在生成摘要...")
        response = self.llm.generate(full_prompt, max_tokens=4000)

        # 解析 JSON
        try:
            # 尝试直接解析
            summary_json = json.loads(response)
        except json.JSONDecodeError:
            # 如果包含 markdown 代码块，提取 JSON
            import re
            json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', response, re.DOTALL)
            if json_match:
                summary_json = json.loads(json_match.group(1))
            else:
                raise ValueError(f"无法解析 JSON 摘要: {response[:200]}")

        return summary_json

    def _json_to_markdown(self, summary_json: dict) -> str:
        """
        将压缩 JSON 转为 Markdown

        Args:
            summary_json: 压缩后的 JSON 摘要

        Returns:
            Markdown 格式的摘要
        """
        lines = []
        lines.append("# 📋 历史对话摘要")
        lines.append("")

        # 1. 任务时间线
        if summary_json.get("task_timeline"):
            lines.append("## 🎯 任务时间线")
            for item in summary_json["task_timeline"]:
                lines.append(f"{item['step']}. **用户请求**：{item['user_request']}")
                lines.append(f"   **操作**：{item['action']}")
                lines.append(f"   **结果**：{item['result']}")
                if item.get('key_output'):
                    lines.append(f"   **输出**：{item['key_output']}")
                if item.get('note'):
                    lines.append(f"   **备注**：{item['note']}")
                lines.append("")

        # 2. 关键工具调用
        if summary_json.get("skill_deltas"):
            lines.append("## 🔧 关键工具调用")
            for item in summary_json["skill_deltas"]:
                lines.append(f"- `{item['tool']}` → {item['action']} → {item['impact']}")
            lines.append("")

        # 3. 重要文件
        if summary_json.get("important_files"):
            lines.append("## 📁 重要文件")
            for item in summary_json["important_files"]:
                lines.append(f"- `{item['path']}` ({item['status']})")
            lines.append("")

        # 4. 当前状态
        if summary_json.get("current_state"):
            state = summary_json["current_state"]
            lines.append("## 📍 当前状态")
            if state.get("just_finished"):
                lines.append(f"- ✅ 刚完成：{state['just_finished']}")
            if state.get("interrupted_at"):
                lines.append(f"- ⏸️  被打断：{state['interrupted_at']}")
            if state.get("next_step"):
                lines.append(f"- 📋 下一步：{state['next_step']}")
            if state.get("waiting_for"):
                lines.append(f"- ⏳ 等待：{state['waiting_for']}")
            lines.append("")

        # 5. 错误记忆
        if summary_json.get("error_memory"):
            lines.append("## ⚠️ 错误记忆")
            for item in summary_json["error_memory"]:
                lines.append(f"- **错误**：{item['error']}")
                lines.append(f"  **纠正**：{item['correction']}")
                lines.append(f"  **教训**：{item['lesson']}")
                lines.append("")

        # 6. 关键用户意图
        if summary_json.get("critical_user_intents"):
            lines.append("## 💡 关键用户意图")
            for item in summary_json["critical_user_intents"]:
                lines.append(f"- (轮{item['turn']}) {item['intent']}")
            lines.append("")

        return "\n".join(lines)


# ============================================
# 使用示例
# ============================================

def demo_simple():
    """简单演示"""
    print("=" * 70)
    print("🤖 Agent 简单演示")
    print("=" * 70)

    agent = Agent()

    # 任务
    task = "列出当前目录的所有 Python 文件"

    print(f"\n📝 用户: {task}\n")

    # 运行
    response = agent.run(task)

    print(f"\n🤖 Agent: {response}\n")

    # 查看上下文
    print("=" * 70)
    print("📋 对话上下文 (JSON)")
    print("=" * 70)
    print(agent.get_context_json())


def demo_interactive():
    """交互式演示"""
    print("=" * 70)
    print("🤖 Agent 交互模式")
    print("=" * 70)

    agent = Agent()

    print("\n💡 提示:")
    print("   - 输入任务，Agent 会使用工具完成")
    print("   - 输入 'quit' 退出")
    print("   - 输入 'reset' 重置对话")
    print("   - 输入 'context' 查看上下文\n")

    while True:
        # 用户输入
        user_input = input("👤 你: ").strip()

        if not user_input:
            continue

        # 命令处理
        if user_input.lower() == 'quit':
            print("\n👋 再见！")
            break

        if user_input.lower() == 'reset':
            agent.reset()
            continue

        if user_input.lower() == 'context':
            print("\n" + agent.get_context_json() + "\n")
            continue

        # 运行 Agent
        print()
        response = agent.run(user_input)
        print(f"\n🤖 Agent: {response}\n")


if __name__ == "__main__":
    import sys

    # 默认交互模式
    print("=" * 70)
    print("🤖 Agent 交互模式")
    print("=" * 70)

    agent = Agent()

    print("\n💡 命令:")
    print("   - 直接输入任务，Agent 会使用工具完成")
    print("   - 'quit' / 'exit' - 退出")
    print("   - 'reset' - 重置对话")
    print("   - 'context' - 查看上下文")
    print("   - 'save' - 保存上下文到文件")
    print("   - '/admin' - 权限模式设置")
    print("   - 'demo' - 运行简单演示\n")

    while True:
        try:
            # 用户输入
            user_input = input("👤 你: ").strip()

            if not user_input:
                continue

            # 退出命令
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n👋 再见！")
                break

            # 重置对话
            if user_input.lower() == 'reset':
                agent.reset()
                continue

            # 查看上下文
            if user_input.lower() == 'context':
                print("\n" + "=" * 70)
                print(agent.get_context_json())
                print("=" * 70 + "\n")
                continue

            # 保存上下文
            if user_input.lower() == 'save':
                from pathlib import Path
                save_path = Path("workspace/temp/agent_context.json")
                save_path.parent.mkdir(parents=True, exist_ok=True)
                agent.save_context(str(save_path))
                continue

            # 运行演示
            if user_input.lower() == 'demo':
                demo_simple()
                continue

            # 权限管理
            if user_input.lower() == '/admin':
                print("\n" + "=" * 70)
                print("🔐 权限模式设置")
                print("=" * 70)

                # 显示当前模式
                current_mode = agent.tool_loader.permission_manager.mode
                print(f"\n当前模式: {current_mode}")

                print("\n请选择权限模式:")
                print("  [1] ask - 编辑前询问（查看操作自动允许）")
                print("  [2] auto - 自动编辑（所有操作自动允许）")
                print("  [0] 取消")
                print("=" * 70)

                choice = input("选择 (1/2/0): ").strip()

                if choice == '1':
                    agent.tool_loader.permission_manager.set_mode("ask")
                elif choice == '2':
                    agent.tool_loader.permission_manager.set_mode("auto")
                elif choice == '0':
                    print("❌ 已取消")
                else:
                    print("⚠️  无效选择")

                print()
                continue

            # 运行 Agent
            print()
            response = agent.run(user_input)
            print(f"\n🤖 Agent: {response}\n")

        except KeyboardInterrupt:
            print("\n\n👋 检测到 Ctrl+C，退出...")
            break
        except Exception as e:
            print(f"\n❌ 错误: {e}")
            import traceback
            traceback.print_exc()
            print()
