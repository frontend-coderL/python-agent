"""集中管理工具注册。"""

from typing import Callable

from app.tools.attraction import get_attraction
from app.tools.weather import get_weather


def build_tool_registry() -> dict[str, Callable[..., str]]:
    """构建提供给智能体调用的工具注册表。"""

    return {
        "get_weather": get_weather,
        "get_attraction": get_attraction,
    }
