"""实现旅行助手的提示词、解析与行动循环。"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable

from app.agents.travel_assistant.prompts import AGENT_SYSTEM_PROMPT
from app.infrastructure.llm import call_llm


@dataclass
class AgentStep:
    """记录智能体单步输出的结构化结果。"""

    thought: str
    action: str


def parse_agent_output(agent_output: str) -> AgentStep:
    """解析智能体输出，确保满足 Thought/Action 的结构要求。"""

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

    match = re.fullmatch(r"Finish\[(.*)\]", action, re.DOTALL)
    if not match:
        raise ValueError(f"无法解析 Finish 动作：{action}")
    return match.group(1).strip()


def parse_tool_action(action: str) -> tuple[str, dict[str, str]]:
    """把函数调用形式的 Action 解析为函数名和参数字典。"""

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

    prompt_history = [f"用户请求: {user_request}"]
    transcript: list[str] = []

    for step_index in range(1, max_steps + 1):
        transcript.append(f"--- 循环 {step_index} ---")
        full_prompt = "\n".join(prompt_history)
        llm_output = call_llm(
            system_prompt=AGENT_SYSTEM_PROMPT,
            prompt=full_prompt,
        )
        if not llm_output:
            raise RuntimeError("大语言模型未返回有效结果，请检查模型配置。")

        transcript.append("模型输出:")
        transcript.append(llm_output)
        prompt_history.append(llm_output)

        try:
            step = parse_agent_output(llm_output)
        except ValueError:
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
            final_answer = parse_finish_action(step.action)
            transcript.append(f"Final Answer: {final_answer}")
            return transcript

        try:
            function_name, arguments = parse_tool_action(step.action)
        except ValueError:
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
            observation = tools[function_name](**arguments)
        else:
            observation = f"错误:未定义的工具 '{function_name}'"

        observation_str = f"Observation: {observation}"
        transcript.append(observation_str)
        transcript.append("=" * 40)
        prompt_history.append(observation_str)

    raise RuntimeError("智能体在限制步数内没有完成任务。")
