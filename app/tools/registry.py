"""集中管理工具注册。"""

from typing import Callable

from app.tools.attraction import get_attraction
from app.tools.weather import get_weather


def build_tool_registry() -> dict[str, Callable[..., str]]:
    """构建提供给智能体调用的工具注册表。"""

    # 这里的 key 必须和模型在 Action 里写出的函数名完全一致。
    # 例如模型输出 get_weather(...)，就会到这里查找同名函数。
    return {
        "get_weather": get_weather,
        "get_attraction": get_attraction,
    }
