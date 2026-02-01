from openai import OpenAI
from typing import List, Dict, Any, Optional
#

class LLMClient:
    def __init__(self, model_name='glm-4-7-251222'):
        self.client = OpenAI(
            base_url="https://ark.cn-beijing.volces.com/api/v3",
            api_key='yourkey'
        )
        self.model_name = model_name

    def generate(self, prompt: str, max_tokens: int = 4000) -> str:
        """
        生成响应

        Args:
            prompt: 输入提示词
            max_tokens: 最大token数（默认4000，约为原来2048的150%）

        Returns:
            生成的文本内容
        """
        completion = self.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "user", "content": prompt}
            ],
            max_tokens=max_tokens
        )
        return completion.choices[0].message.content

    def generate_with_tools(
        self,
        messages: List[Dict[str, str]],
        tools: Optional[List[Dict[str, Any]]] = None,
        max_tokens: int = 4000
    ) -> Any:
        """
        使用工具进行生成（支持 function calling）

        Args:
            messages: 对话消息列表
            tools: 工具列表（OpenAI format）
            max_tokens: 最大 token 数

        Returns:
            OpenAI 响应对象
        """
        kwargs = {
            "model": self.model_name,
            "messages": messages,
            "max_tokens": max_tokens
        }

        # 如果提供了工具，添加到参数中
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = "auto"  # 让模型自动决定是否使用工具

        completion = self.client.chat.completions.create(**kwargs)
        return completion


# 可选模型：doubao-seed-1-8-251228；deepseek-v3-2-251201；glm