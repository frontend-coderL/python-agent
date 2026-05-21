"""工具注册表。

这个文件位于工具层，负责建立工具名到实际函数的映射关系。
在当前 demo 里，Agent 会根据模型输出的函数名到这里查找可执行工具。
"""

from typing import Callable

from app.tools.attraction import get_attraction
from app.tools.weather import get_weather


def build_tool_registry() -> dict[str, Callable[..., str]]:
    """构建提供给智能体调用的工具注册表。"""

    # 返回值类型 `dict[str, Callable[..., str]]` 可以这样理解：
    # - key 是工具名字，也就是字符串
    # - value 是可以被调用的函数
    # - 这些函数执行后都应该返回字符串
    #
    # 这里的 key 必须和模型在 Action 里写出的函数名完全一致。
    # 例如模型输出 get_weather(...)，就会到这里查找同名函数。
    return {
        "get_weather": get_weather,
        "get_attraction": get_attraction,
    }
