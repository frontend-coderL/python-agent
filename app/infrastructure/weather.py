"""封装天气服务相关的外部请求。

这个文件只负责和 `wttr.in` 通信，并把返回结果整理成简单字符串。
上层工具函数不需要关心：

- 请求 URL 怎么拼
- 查询参数怎么传
- JSON 结构长什么样
- 异常怎么处理
"""

from __future__ import annotations

import requests

WTTR_URL_TEMPLATE = "https://wttr.in/{city}"


def query_current_weather_summary(city: str) -> str:
    """通过 wttr.in 查询指定城市的真实天气摘要。"""

    # 这里拼出最终请求地址，真正的查询参数会在 requests.get 里通过 params 传入。
    # `str.format(...)` 是 Python 常见的字符串模板写法之一。
    url = WTTR_URL_TEMPLATE.format(city=city)

    try:
        response = requests.get(
            url,
            # wttr.in 支持 format=j1，表示返回 JSON，方便程序解析。
            params={"format": "j1"},
            timeout=10,
        )
        # `raise_for_status()` 会在 HTTP 状态码是 4xx / 5xx 时直接抛异常，
        # 这样我们就不用手动写很多状态码判断。
        response.raise_for_status()
        data = response.json()

        # wttr.in 的当前天气信息放在 current_condition 的第一个元素里。
        # `data["current_condition"][0]` 这种写法要连续经过：
        # 字典取值 -> 列表取第一个元素。
        current_condition = data["current_condition"][0]
        weather_desc = current_condition["weatherDesc"][0]["value"]
        temp_c = current_condition["temp_C"]

        return f"{city}当前天气:{weather_desc}，气温{temp_c}摄氏度"
    except requests.exceptions.RequestException as exc:
        # `as exc` 表示把捕获到的异常对象起名为 `exc`，方便后面拼进错误信息。
        return f"错误:查询天气时遇到网络问题 - {exc}"
    except (KeyError, IndexError) as exc:
        # 这里一次捕获两类异常：
        # - `KeyError` 说明字典里缺少预期字段
        # - `IndexError` 说明列表下标访问失败
        return f"错误:解析天气数据失败，可能是城市名称无效 - {exc}"
