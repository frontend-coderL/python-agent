"""封装大模型调用逻辑。"""

from __future__ import annotations

import os

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover - 兼容未安装依赖的场景
    # 这里不直接报错，是为了让模块在缺少依赖时也能被正常导入。
    OpenAI = None


class OpenAICompatibleClient:
    """封装兼容 OpenAI 接口的大语言模型客户端。"""

    def __init__(self, model: str, api_key: str, base_url: str | None) -> None:
        """初始化模型名称和 OpenAI 兼容客户端。"""

        # 这里用的是 OpenAI 官方 SDK，但 base_url 可以指向别的兼容服务。
        # 所以它既能接 OpenAI，也能接 MiniMax 这类 OpenAI 兼容接口。
        self.model = model
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url,
        )

    def generate(self, prompt: str, system_prompt: str) -> str | None:
        """调用 LLM 接口并返回文本结果。"""

        try:
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ]
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                stream=False,
                # MiniMax 支持把思考内容拆出去，能减少正文里混入 <think> 等内容。
                extra_body={"reasoning_split": True},
            )
            answer = response.choices[0].message.content
            if isinstance(answer, str):
                return answer.strip()
            return None
        except Exception:  # pragma: no cover - 兼容第三方兼容接口异常
            return None


def call_llm(
    system_prompt: str,
    prompt: str,
) -> str | None:
    """在配置了模型环境变量时调用 LLM 生成 Thought/Action。"""

    # 这里把模型配置统一从环境变量读取，避免把密钥和模型名写死在代码里。
    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("OPENAI_BASE_URL")
    model_name = os.getenv("OPENAI_MODEL")
    if not api_key or not model_name or OpenAI is None:
        return None

    # 上层只需要调用 call_llm，不需要关心底层客户端如何初始化。
    client = OpenAICompatibleClient(
        model=model_name,
        api_key=api_key,
        base_url=base_url,
    )
    return client.generate(prompt=prompt, system_prompt=system_prompt)
