"""定义景点推荐工具。"""

from __future__ import annotations

import os

from tavily import TavilyClient


def get_attraction(city: str, weather: str) -> str:
    """根据城市和天气，使用 Tavily 搜索并返回景点推荐。"""

    # Tavily 需要单独的 API Key，这里直接从环境变量里读取。
    api_key = os.environ.get("TAVILY_API_KEY")
    if not api_key:
        return "错误:未配置TAVILY_API_KEY环境变量。"

    tavily = TavilyClient(api_key=api_key)
    # query 不是给用户看的，而是发给搜索引擎的检索语句。
    query = f"'{city}' 在'{weather}'天气下最值得去的旅游景点推荐及理由"

    try:
        response = tavily.search(
            query=query,
            search_depth="basic",
            include_answer=True,
        )

        # Tavily 有时会直接返回一段总结好的 answer，优先使用它。
        if response.get("answer"):
            return response["answer"]

        formatted_results = []
        # 如果没有 answer，就把原始搜索结果整理成可读文本。
        for result in response.get("results", []):
            formatted_results.append(
                f"- {result['title']}: {result['content']}"
            )

        if not formatted_results:
            return "抱歉，没有找到相关的旅游景点推荐。"

        return "根据搜索，为您找到以下信息:\n" + "\n".join(
            formatted_results
        )
    except Exception as exc:  # pragma: no cover - 第三方接口异常
        return f"错误:执行Tavily搜索时出现问题 - {exc}"
