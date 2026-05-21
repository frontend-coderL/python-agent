"""集中管理工具注册。

这个文件的核心作用是建立一张“工具名 -> 实际函数”的映射表。
模型只能生成字符串形式的工具名，比如 `get_weather(...)`，
而 Python 真正能执行的是函数对象，所以中间需要这一层注册表来做桥接。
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
