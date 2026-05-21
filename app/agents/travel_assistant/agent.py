"""实现旅行助手的提示词、解析与行动循环。

这个文件可以看成整个 demo 的“核心大脑”。
如果你第一次学习 Agent，先理解这个文件，再看工具层和模型层会更容易。

一轮循环的数据流如下：

1. 从 `user_request` 开始，先放进 `prompt_history`
2. 把 `prompt_history` 拼成一个完整 prompt
3. 调用 `call_llm()`，让模型产出一对 `Thought / Action`
4. 解析 `Action`
5. 如果 `Action` 是工具调用，就去 `tools` 注册表里找到对应函数执行
6. 工具返回的结果会被包装成 `Observation`
7. 把 `Observation` 追加回 `prompt_history`
8. 再进入下一轮循环，让模型基于最新上下文继续思考
9. 如果 `Action` 是 `Finish[...]`，说明任务结束，直接返回最终答案

可以把它类比成一个前端里的事件循环：

- `prompt_history` 像持续累积的状态
- `call_llm()` 像根据当前状态计算“下一步动作”
- `tools` 像可以触发副作用的异步能力
- `Observation` 像副作用执行完后回写的新状态

这个 demo 没有引入复杂框架，而是用一个文件把 Agent 最小闭环讲清楚。
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable

from app.agents.travel_assistant.prompts import AGENT_SYSTEM_PROMPT
from app.infrastructure.llm import call_llm


@dataclass
class AgentStep:
    """记录智能体单步输出的结构化结果。"""

    # thought 是模型当前这一步的思考说明。
    thought: str
    # action 是真正要执行的动作，比如调用工具或 Finish[...]。
    action: str


def parse_agent_output(agent_output: str) -> AgentStep:
    """解析智能体输出，确保满足 Thought/Action 的结构要求。"""

    # 这里用正则把模型输出拆成两部分：
    # 1. Thought: 解释当前为什么这么做
    # 2. Action: 真正可执行的动作
    thought_match = re.search(
        r"Thought:\s*(.+?)\s*Action:",
        agent_output,
        re.DOTALL,
    )
    action_match = re.search(r"Action:\s*(.+)$", agent_output, re.DOTALL)
    if not thought_match or not action_match:
        raise ValueError(f"智能体输出格式不合法：{agent_output}")

    return AgentStep(
        thought=thought_match.group(1).strip(),
        action=action_match.group(1).strip(),
    )


def parse_finish_action(action: str) -> str:
    """解析 Finish[...] 动作并提取最终答案。"""

    # Finish[...] 表示 Agent 认为信息已经足够，可以直接回答用户。
    match = re.fullmatch(r"Finish\[(.*)\]", action, re.DOTALL)
    if not match:
        raise ValueError(f"无法解析 Finish 动作：{action}")
    return match.group(1).strip()


def parse_tool_action(action: str) -> tuple[str, dict[str, str]]:
    """把函数调用形式的 Action 解析为函数名和参数字典。"""

    # 这里把 get_weather(city="北京") 解析成：
    # function_name = "get_weather"
    # arguments = {"city": "北京"}
    match = re.fullmatch(r"([a-zA-Z_][a-zA-Z0-9_]*)\((.*)\)", action)
    if not match:
        raise ValueError(f"无法解析工具调用：{action}")

    function_name = match.group(1)
    raw_arguments = match.group(2).strip()
    if not raw_arguments:
        return function_name, {}

    argument_pairs = re.findall(
        r'([a-zA-Z_][a-zA-Z0-9_]*)="([^"]*)"',
        raw_arguments,
    )
    if not argument_pairs:
        raise ValueError(f"无法解析工具参数：{action}")
    return function_name, dict(argument_pairs)


def run_agent(
    user_request: str,
    tools: dict[str, Callable[..., str]],
    max_steps: int = 5,
) -> list[str]:
    """执行旅行助手的循环推理，直到返回 Finish 结果。"""

    # prompt_history 会持续累积上下文，类似前端里的会话状态。
    # 每次循环都会把最新的 Observation 追加进去，再交给模型继续推理。
    prompt_history = [f"用户请求: {user_request}"]
    # transcript 用来保存打印给用户看的完整运行轨迹。
    transcript: list[str] = []

    for step_index in range(1, max_steps + 1):
        transcript.append(f"--- 循环 {step_index} ---")
        # 把历史上下文拼成一个完整 prompt，交给模型决定下一步动作。
        full_prompt = "\n".join(prompt_history)
        llm_output = call_llm(
            system_prompt=AGENT_SYSTEM_PROMPT,
            prompt=full_prompt,
        )
        if not llm_output:
            raise RuntimeError("大语言模型未返回有效结果，请检查模型配置。")

        transcript.append("模型输出:")
        transcript.append(llm_output)
        # 模型原始输出也要放回上下文，这样下一轮模型能“看到自己上一步说了什么”。
        prompt_history.append(llm_output)

        try:
            step = parse_agent_output(llm_output)
        except ValueError:
            # 这里不直接崩掉，而是把格式错误包装成 Observation 再喂回模型，
            # 让模型在下一轮自己纠正输出格式。
            observation = (
                "错误: 未能解析到 Action 字段。请确保回复严格遵循 "
                "'Thought: ... Action: ...' 格式。"
            )
            observation_str = f"Observation: {observation}"
            transcript.append(observation_str)
            transcript.append("=" * 40)
            prompt_history.append(observation_str)
            continue

        if step.action.startswith("Finish[") and step.action.endswith("]"):
            # 一旦模型给出 Finish[...]，说明循环结束，不再调用工具。
            final_answer = parse_finish_action(step.action)
            transcript.append(f"Final Answer: {final_answer}")
            return transcript

        try:
            function_name, arguments = parse_tool_action(step.action)
        except ValueError:
            # 这里和上面的格式错误处理思路一样：把错误作为 Observation 返给模型。
            observation = (
                "错误: 未能解析工具调用。请确保 Action 使用 "
                'function_name(arg_name="arg_value") 格式。'
            )
            observation_str = f"Observation: {observation}"
            transcript.append(observation_str)
            transcript.append("=" * 40)
            prompt_history.append(observation_str)
            continue

        if function_name in tools:
            # 通过工具名从注册表里找到实际函数并执行。
            observation = tools[function_name](**arguments)
        else:
            observation = f"错误:未定义的工具 '{function_name}'"

        # 工具执行结果会变成下一轮推理的输入。
        observation_str = f"Observation: {observation}"
        transcript.append(observation_str)
        transcript.append("=" * 40)
        prompt_history.append(observation_str)

    raise RuntimeError("智能体在限制步数内没有完成任务。")
