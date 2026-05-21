"""定义天气查询工具。"""

from app.infrastructure.weather import query_current_weather_summary


def get_weather(city: str) -> str:
    """调用天气基础设施模块，返回城市天气摘要。"""

    # tools 层保留一个很薄的包装函数，方便 Agent 只关心“调用什么工具”，
    # 而不用知道具体天气 API 是怎么接入的。
    return query_current_weather_summary(city)
