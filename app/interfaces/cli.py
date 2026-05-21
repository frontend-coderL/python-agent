"""负责命令行场景下的应用启动。"""

from app.agents.travel_assistant import (
    AGENT_SYSTEM_PROMPT,
    DEFAULT_USER_TASK,
    run_agent,
)
from app.tools.registry import build_tool_registry


def run_demo() -> None:
    """运行分步旅行助手示例，并打印完整推理过程。"""

    tools = build_tool_registry()
    transcript = run_agent(DEFAULT_USER_TASK, tools=tools)
    print("=== AGENT SYSTEM PROMPT ===")
    print(AGENT_SYSTEM_PROMPT)
    print()
    print(f"用户请求: {DEFAULT_USER_TASK}")
    print()
    print("=== AGENT RUN ===")
    for line in transcript:
        print(line)
