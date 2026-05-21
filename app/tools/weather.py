"""定义天气查询工具。"""

from app.infrastructure.weather import query_current_weather_summary


def get_weather(city: str) -> str:
    """调用天气基础设施模块，返回城市天气摘要。"""

    return query_current_weather_summary(city)
