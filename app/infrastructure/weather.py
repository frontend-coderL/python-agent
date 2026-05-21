"""封装天气服务相关的外部请求。"""

from __future__ import annotations

import requests

WTTR_URL_TEMPLATE = "https://wttr.in/{city}"


def query_current_weather_summary(city: str) -> str:
    """通过 wttr.in 查询指定城市的真实天气摘要。"""

    # 这里拼出最终请求地址，真正的查询参数会在 requests.get 里通过 params 传入。
    url = WTTR_URL_TEMPLATE.format(city=city)

    try:
        response = requests.get(
            url,
            # wttr.in 支持 format=j1，表示返回 JSON，方便程序解析。
            params={"format": "j1"},
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()

        # wttr.in 的当前天气信息放在 current_condition 的第一个元素里。
        current_condition = data["current_condition"][0]
        weather_desc = current_condition["weatherDesc"][0]["value"]
        temp_c = current_condition["temp_C"]

        return f"{city}当前天气:{weather_desc}，气温{temp_c}摄氏度"
    except requests.exceptions.RequestException as exc:
        return f"错误:查询天气时遇到网络问题 - {exc}"
    except (KeyError, IndexError) as exc:
        return f"错误:解析天气数据失败，可能是城市名称无效 - {exc}"
