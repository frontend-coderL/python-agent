## 项目说明

这是一个最小可运行的 Python 智能旅行助手示例，演示如何通过 `Thought + Action`
的循环方式完成分步任务。

当前示例围绕以下用户请求展开：

```text
你好，请帮我查询一下今天北京的天气，然后根据天气推荐一个合适的旅游景点。
```

智能体会按如下顺序执行：

1. 先调用 `get_weather(city: str)` 查询天气。
2. 再根据天气结果调用 `get_attraction(city: str, weather: str)` 推荐景点。
3. 最终输出 `Finish[...]` 形式的答案。

## 推荐结构

当前项目采用的是 Python agent 项目里比较主流、也比较稳的分层方式：

- `interfaces`：对外入口层，比如 CLI、HTTP、消息消费入口。
- `agents`：智能体编排层，负责推理循环、提示词、输出解析。
- `tools`：工具层，暴露给智能体调用的函数接口。
- `config`：配置层，负责 `.env` 加载和运行时配置管理。
- `infrastructure`：基础设施层，封装 OpenAI、天气接口等外部依赖。

这种结构的优点是：

- 入口和核心逻辑解耦，`main.py` 不会越写越胖。
- 智能体编排和外部 API 调用分离，后续更容易替换模型或天气源。
- 工具层作为明确的 `seam`，更适合后面扩展多工具、多智能体。
- 内部结构保持轻量，适合学习和演示基本 agent 开发流程。

## 目录结构

```text
python-agent/
├── app/
│   ├── agents/
│   │   └── travel_assistant/
│   │       ├── agent.py
│   │       └── prompts.py
│   ├── config/
│   │   └── env.py
│   ├── infrastructure/
│   │   ├── llm.py
│   │   └── weather.py
│   ├── interfaces/
│   │   └── cli.py
│   ├── tools/
│   │   ├── attraction.py
│   │   ├── registry.py
│   │   └── weather.py
│   └── __init__.py
└── main.py
```

- `main.py`：项目入口文件，只负责启动应用。
- `app/interfaces/cli.py`：命令行入口，负责装配并运行 demo。
- `app/agents/travel_assistant/`：旅行助手智能体模块，负责提示词、解析和推理编排。
- `app/tools/`：提供给智能体直接调用的工具接口。
- `app/config/`：负责 `.env` 加载和配置管理。
- `app/infrastructure/`：管理外部模型和天气服务接入。

## 运行方式

确保当前环境已经安装项目依赖，然后执行：

```bash
uv run python main.py
```

项目启动时会自动读取根目录下的 `.env` 文件，你可以把
`TAVILY_API_KEY`、`OPENAI_API_KEY` 等本地密钥放在其中。

可以参考项目根目录下的 `.env.example` 创建本地 `.env` 文件。

如果已经配置了 `OPENAI_API_KEY`，程序会优先调用大模型生成
`Thought / Action`。

## 实现说明

- `AGENT_SYSTEM_PROMPT`：保存在 `app/agents/travel_assistant/prompts.py`。
- `run_agent()`：保存在 `app/agents/travel_assistant/agent.py`，负责 Thought / Action 主循环。
- `parse_agent_output()`、`parse_tool_action()` 和 `parse_finish_action()`：保存在 `app/agents/travel_assistant/agent.py`。
- `get_weather()` 和 `get_attraction()`：保存在 `app/tools/`，作为智能体可调用工具。
- `load_env_file()`：保存在 `app/config/env.py`，负责启动时加载 `.env`。
- `call_llm()`：保存在 `app/infrastructure/llm.py`，统一封装 OpenAI 兼容模型调用，当前支持 MiniMax。
- `query_current_weather_summary()`：保存在 `app/infrastructure/weather.py`，当前通过免费的 `wttr.in` 查询真实天气。
- 当前流程依赖真实模型输出，不再包含规则兜底逻辑。
- `get_attraction()`：当前通过 Tavily Search API 检索互联网内容，基于城市和天气生成景点推荐，需要配置 `TAVILY_API_KEY`。

## 示例输出

程序运行后会打印完整轨迹，类似如下：

```text
--- 循环 1 ---
模型输出:
Thought: 用户先要求查询北京今天的天气，我需要先调用天气工具获取观察结果。
Action: get_weather(city="北京")
Observation: 北京当前天气:Partly Cloudy ，气温22摄氏度
========================================

--- 循环 2 ---
模型输出:
Thought: 我已经获得天气结果，下一步需要基于天气为北京推荐合适景点。
Action: get_attraction(city="北京", weather="多云")
Observation: 在多云天气下，北京最值得去的景点是故宫和中国国家博物馆。
========================================

--- 循环 3 ---
模型输出:
Thought: 我已经获得完整信息，可以直接回答用户。
Action: Finish[根据查询结果，北京今天天气为多云，气温22摄氏度，推荐前往故宫或中国国家博物馆。]
```
