"""旅行助手模块导出入口。

这个文件位于旅行助手子包根目录，负责统一导出最常用的公开能力。
在当前 demo 里，对外主要暴露提示词、默认任务和主循环函数。
"""

from .agent import run_agent
from .prompts import AGENT_SYSTEM_PROMPT, DEFAULT_USER_TASK

# 这里同样通过 `__all__` 明确声明这个子包对外暴露的公共名称。
__all__ = ["AGENT_SYSTEM_PROMPT", "DEFAULT_USER_TASK", "run_agent"]
