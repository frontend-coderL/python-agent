"""封装大模型调用逻辑。

这个文件负责把“怎么调用模型”这件事单独隔离出来。
对上层 Agent 来说，它只需要知道：

1. 给我一个系统提示词
2. 给我一个当前轮次的 prompt
3. 我返回模型生成的文本

至于底层是 OpenAI 还是 MiniMax 兼容接口、参数长什么样，
这些细节都收敛在这里。
"""

from __future__ import annotations

import os

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover - 兼容未安装依赖的场景
    # 这里不直接报错，是为了让模块在缺少依赖时也能被正常导入。
    OpenAI = None
    # `try / except ImportError` 是 Python 里常见的“可选依赖”写法。
    # 意思是：如果这个库没装，也先别让整个模块直接崩掉，
    # 而是留到真正调用时再决定怎么处理。


class OpenAICompatibleClient:
    """封装兼容 OpenAI 接口的大语言模型客户端。"""

    def __init__(self, model: str, api_key: str, base_url: str | None) -> None:
        """初始化模型名称和 OpenAI 兼容客户端。"""

        # 这里用的是 OpenAI 官方 SDK，但 base_url 可以指向别的兼容服务。
        # 所以它既能接 OpenAI，也能接 MiniMax 这类 OpenAI 兼容接口。
        # `str | None` 是 Python 3.10+ 的联合类型写法，
        # 表示这个参数要么是字符串，要么是 `None`。
        self.model = model
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url,
        )

    def generate(self, prompt: str, system_prompt: str) -> str | None:
        """调用 LLM 接口并返回文本结果。"""

        try:
            # 大多数聊天模型接口都要求把输入组织成 `messages` 列表，
            # 每一项都带有一个 `role`，比如 system / user / assistant。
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
            # 这里通过一层一层取值拿到最终文本：
            # response -> choices[0] -> message -> content
            answer = response.choices[0].message.content
            if isinstance(answer, str):
                # `isinstance(answer, str)` 是一个运行时类型检查。
                # 因为某些兼容接口返回的数据形态可能不完全一致，所以这里做一次保险判断。
                return answer.strip()
            return None
        except Exception:  # pragma: no cover - 兼容第三方兼容接口异常
            # 这里统一吞掉异常，返回 `None` 给上层处理。
            # 对学习 demo 来说，这样比把第三方 SDK 的复杂异常直接抛到最外层更容易理解。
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
        # 这里返回 `None`，表示“当前无法调用模型”。
        # 上层 Agent 会把它当成运行失败来处理。
        return None

    # 上层只需要调用 call_llm，不需要关心底层客户端如何初始化。
    client = OpenAICompatibleClient(
        model=model_name,
        api_key=api_key,
        base_url=base_url,
    )
    return client.generate(prompt=prompt, system_prompt=system_prompt)
