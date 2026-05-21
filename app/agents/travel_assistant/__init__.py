"""旅行助手智能体模块导出。

外部模块一般不需要关心 `travel_assistant` 目录里的内部文件怎么拆分，
只要从这里拿到最常用的几个公开能力即可：
- 系统提示词
- 默认示例任务
- Agent 主循环函数
"""

from .agent import run_agent
from .prompts import AGENT_SYSTEM_PROMPT, DEFAULT_USER_TASK

# 这里同样通过 `__all__` 明确声明这个子包对外暴露的公共名称。
__all__ = ["AGENT_SYSTEM_PROMPT", "DEFAULT_USER_TASK", "run_agent"]
