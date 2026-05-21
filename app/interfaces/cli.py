"""负责命令行场景下的应用启动。

这个文件相当于“界面层”。
在当前 demo 里，界面非常简单，就是命令行打印文本，所以这里只做：

1. 组装工具
2. 调用 Agent
3. 把运行轨迹按顺序打印出来

如果以后要把这个 demo 改成 Web 页面、接口服务或聊天机器人，
通常改的主要就是这一层，而不是 Agent 核心循环。
"""

from app.agents.travel_assistant import (
    AGENT_SYSTEM_PROMPT,
    DEFAULT_USER_TASK,
    run_agent,
)
from app.tools.registry import build_tool_registry


def run_demo() -> None:
    """运行分步旅行助手示例，并打印完整推理过程。"""

    # 先把所有可用工具组装成一个注册表，后续 Agent 会按名字查找工具。
    tools = build_tool_registry()
    # run_agent 只返回一份文本轨迹，CLI 负责把轨迹打印出来。
    transcript = run_agent(DEFAULT_USER_TASK, tools=tools)
    print("=== AGENT SYSTEM PROMPT ===")
    print(AGENT_SYSTEM_PROMPT)
    print()
    print(f"用户请求: {DEFAULT_USER_TASK}")
    print()
    print("=== AGENT RUN ===")
    # transcript 里的每一行都代表一次循环中的一个输出片段。
    # 这里用 `for line in transcript` 逐行打印，而不是一次性 `print(transcript)`，
    # 是因为 transcript 本身是字符串列表，逐行打印可读性更好。
    for line in transcript:
        print(line)
