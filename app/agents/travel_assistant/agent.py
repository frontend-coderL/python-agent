"""旅行助手主循环实现。

这个文件位于智能体层，负责组织提示词、解析模型输出并驱动行动循环。
在当前 demo 里，它主要承担：
1. 维护 `prompt_history`
2. 调用 `call_llm()` 获取 `Thought / Action`
3. 解析 `Action` 并执行工具或结束任务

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
# `from __future__ import annotations` 是一个相对“Python 风格”的写法。
# 它会让类型标注先以字符串形式延后处理，减少前向引用和部分类型解析问题。
# 对初学者来说，可以先把它理解成：让下面这些 `list[str]`、`tuple[...]`、
# `dict[str, str]` 之类的类型提示用起来更顺手。

import re
from dataclasses import dataclass
from typing import Callable

from app.agents.travel_assistant.prompts import AGENT_SYSTEM_PROMPT
from app.infrastructure.llm import call_llm

# `@dataclass` 会帮我们自动生成 `__init__`、`__repr__` 等常用方法。
# 这样这个类更像一个“只负责装数据的小对象”，不用手写一堆样板代码。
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
    #
    # `re.DOTALL` 表示让 `.` 也能匹配换行符。
    # 因为模型输出的 Thought 很可能不止一行，所以这里要允许跨行匹配。
    thought_match = re.search(
        r"Thought:\s*(.+?)\s*Action:",
        agent_output,
        re.DOTALL,
    )
    # 这里的 `(.+?)` 里，`+?` 是“非贪婪匹配”：
    # 它会尽量少吃字符，直到遇到后面的 `Action:` 为止。
    # 这样可以避免把整个字符串都吞进去，导致 Thought/Action 分界不清。
    action_match = re.search(r"Action:\s*(.+)$", agent_output, re.DOTALL)
    if not thought_match or not action_match:
        raise ValueError(f"智能体输出格式不合法：{agent_output}")

    # `AgentStep(...)` 是在创建 dataclass 实例。
    # 返回结构化对象后，后面的主循环就不用自己手动切字符串了。
    return AgentStep(
        thought=thought_match.group(1).strip(),
        action=action_match.group(1).strip(),
    )


def parse_finish_action(action: str) -> str:
    """解析 Finish[...] 动作并提取最终答案。"""

    # Finish[...] 表示 Agent 认为信息已经足够，可以直接回答用户。
    # `re.fullmatch(...)` 要求整个字符串从头到尾都符合模式，
    # 比 `re.search(...)` 更严格，适合这里这种“协议格式校验”场景。
    match = re.fullmatch(r"Finish\[(.*)\]", action, re.DOTALL)
    if not match:
        raise ValueError(f"无法解析 Finish 动作：{action}")
    return match.group(1).strip()


def parse_tool_action(action: str) -> tuple[str, dict[str, str]]:
    """把函数调用形式的 Action 解析为函数名和参数字典。"""

    # 返回值类型里的 `tuple[str, dict[str, str]]` 可以这样理解：
    # - 第一个位置放工具名，比如 `"get_weather"`
    # - 第二个位置放参数字典，比如 `{"city": "北京"}`
    #
    # 也就是说，这个函数最终返回的是：
    # ("工具名", {"参数名": "参数值"})
    #
    # 这里把 get_weather(city="北京") 解析成：
    # function_name = "get_weather"
    # arguments = {"city": "北京"}
    match = re.fullmatch(r"([a-zA-Z_][a-zA-Z0-9_]*)\((.*)\)", action)
    if not match:
        raise ValueError(f"无法解析工具调用：{action}")

    function_name = match.group(1)
    raw_arguments = match.group(2).strip()
    if not raw_arguments:
        # 允许无参数工具调用，例如 some_tool()
        return function_name, {}

    # `re.findall(...)` 会把所有符合条件的参数对一次性提取出来。
    # 这里要求参数形式必须像：arg_name="arg_value"
    # 这个 demo 故意只支持最简单、最容易读懂的字符串参数格式。
    argument_pairs = re.findall(
        r'([a-zA-Z_][a-zA-Z0-9_]*)="([^"]*)"',
        raw_arguments,
    )
    if not argument_pairs:
        raise ValueError(f"无法解析工具参数：{action}")
    # `dict(argument_pairs)` 会把 `[("city", "北京")]`
    # 转成 `{"city": "北京"}`，方便后面用 `**arguments` 传参。
    return function_name, dict(argument_pairs)


def run_agent(
    user_request: str,
    tools: dict[str, Callable[..., str]],
    max_steps: int = 5,
) -> list[str]:
    """执行旅行助手的循环推理，直到返回 Finish 结果。"""

    # 参数类型里的 `Callable[..., str]` 可以理解成：
    # `tools` 这个字典里放的是“可调用对象”，也就是函数。
    # `...` 表示这里不严格限制参数列表长什么样，
    # 但要求这些函数调用后最终返回 `str`。
    #
    # prompt_history 会持续累积上下文，类似前端里的会话状态。
    # 每次循环都会把最新的 Observation 追加进去，再交给模型继续推理。
    prompt_history = [f"用户请求: {user_request}"]
    # transcript 用来保存打印给用户看的完整运行轨迹。
    transcript: list[str] = []

    # `range(1, max_steps + 1)` 是 Python 里常见的“包含起点、不包含终点”写法。
    # 因为 range 的右边界默认取不到，所以这里要写成 `max_steps + 1`。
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
        # 这一步很关键：如果不把模型自己的输出写回历史，
        # 下一轮它就像“失忆”了一样，不知道自己刚刚做过什么。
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
            # `continue` 表示立刻结束本轮循环，直接进入下一轮。
            # 这里的意思是：这轮先不执行工具，而是把错误信息喂回模型重试。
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
            # 再次用 `continue` 跳到下一轮，让模型根据错误提示修正调用格式。
            continue

        if function_name in tools:
            # 通过工具名从注册表里找到实际函数并执行。
            # `tools[function_name](**arguments)` 里的 `**arguments`
            # 是 Python 很常见但初学者容易陌生的“字典解包传参”。
            # 例如 `{"city": "北京"}` 会被展开成 `city="北京"`。
            observation = tools[function_name](**arguments)
        else:
            observation = f"错误:未定义的工具 '{function_name}'"

        # 工具执行结果会变成下一轮推理的输入。
        observation_str = f"Observation: {observation}"
        transcript.append(observation_str)
        transcript.append("=" * 40)
        prompt_history.append(observation_str)

    raise RuntimeError("智能体在限制步数内没有完成任务。")
