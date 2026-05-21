# Python Agent Demo

一个用于学习 Agent 基本开发方式的 Python demo。

这个项目演示了一个最小但完整的智能体执行流程：

1. 接收用户任务
2. 让大模型生成 `Thought / Action`
3. 按 `Action` 调用工具
4. 把 `Observation` 继续喂给模型
5. 最终输出 `Finish[...]`

当前示例围绕这句用户请求展开：

```text
你好，请帮我查询一下今天北京的天气，然后根据天气推荐一个合适的旅游景点。
```

## 你可以学到什么

- 一个最基础的 Agent 行动循环是怎么写的
- 如何用大模型驱动 `Thought -> Action -> Observation -> Finish`
- 如何把天气查询、搜索推荐封装成 Agent 可调用工具
- 如何组织一个轻量但清晰的 Agent 项目结构
- 如何通过 `.env` 管理模型与工具密钥

## 快速开始

### 1. 安装依赖

项目要求 Python `>=3.12`。

```bash
uv sync
```

如果你本地没有 `uv`，也可以自行用 `pip` 安装依赖。

### 2. 配置环境变量

复制模板文件：

```bash
cp .env.example .env
```

然后填写你自己的密钥：

- `TAVILY_API_KEY`
- `OPENAI_API_KEY`
- `OPENAI_BASE_URL`
- `OPENAI_MODEL`

`TAVILY_API_KEY` 可以在 [Tavily 控制台](https://app.tavily.com/home) 获取。

当前示例默认使用 OpenAI 兼容接口接 MiniMax。

### 3. 运行项目

```bash
uv run python main.py
```

运行后你会看到完整的循环过程，包括：

- 模型输出的 `Thought / Action`
- 工具执行后的 `Observation`
- 最终的 `Final Answer`

## 项目结构

这个 demo 保留了学习 Agent 开发时最常见的几层：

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
├── .env.example
├── main.py
└── README.md
```

各目录职责如下：

- `main.py`：项目入口，只负责启动应用
- `app/interfaces/`：入口层，这里是 CLI 启动逻辑
- `app/agents/`：Agent 主逻辑，包括 prompt、解析和行动循环
- `app/tools/`：提供给 Agent 调用的工具
- `app/infrastructure/`：外部服务接入，比如 LLM 和天气服务
- `app/config/`：配置与 `.env` 加载

## 代码从哪里看起

如果你是第一次看 Agent 项目，建议按这个顺序阅读：

1. [main.py](file:///Users/zhonglvshiqi/Desktop/code-demo/python-stu/python-agent/main.py)
2. [cli.py](file:///Users/zhonglvshiqi/Desktop/code-demo/python-stu/python-agent/app/interfaces/cli.py)
3. [agent.py](file:///Users/zhonglvshiqi/Desktop/code-demo/python-stu/python-agent/app/agents/travel_assistant/agent.py)
4. [prompts.py](file:///Users/zhonglvshiqi/Desktop/code-demo/python-stu/python-agent/app/agents/travel_assistant/prompts.py)
5. [registry.py](file:///Users/zhonglvshiqi/Desktop/code-demo/python-stu/python-agent/app/tools/registry.py)
6. [weather.py](file:///Users/zhonglvshiqi/Desktop/code-demo/python-stu/python-agent/app/tools/weather.py)
7. [attraction.py](file:///Users/zhonglvshiqi/Desktop/code-demo/python-stu/python-agent/app/tools/attraction.py)
8. [llm.py](file:///Users/zhonglvshiqi/Desktop/code-demo/python-stu/python-agent/app/infrastructure/llm.py)

## Agent 是怎么工作的

这个 demo 的核心在 [agent.py](file:///Users/zhonglvshiqi/Desktop/code-demo/python-stu/python-agent/app/agents/travel_assistant/agent.py)。

每一轮大致做这几件事：

1. 把用户请求和历史 `Observation` 拼成 prompt
2. 调用大模型生成一对 `Thought / Action`
3. 解析 `Action`
4. 如果是工具调用，就执行对应工具
5. 把工具结果记为 `Observation`
6. 继续下一轮
7. 如果动作是 `Finish[...]`，就结束任务

这是一种非常典型的 ReAct 风格简化实现。

## 工具说明

### `get_weather(city: str)`

- 文件： [weather.py](file:///Users/zhonglvshiqi/Desktop/code-demo/python-stu/python-agent/app/tools/weather.py)
- 作用：查询真实天气
- 数据来源： [weather.py](file:///Users/zhonglvshiqi/Desktop/code-demo/python-stu/python-agent/app/infrastructure/weather.py) 中接入的 `wttr.in`

### `get_attraction(city: str, weather: str)`

- 文件： [attraction.py](file:///Users/zhonglvshiqi/Desktop/code-demo/python-stu/python-agent/app/tools/attraction.py)
- 作用：根据城市和天气搜索景点推荐
- 数据来源：Tavily Search API
- 官网地址：[https://app.tavily.com/home](https://app.tavily.com/home)

## 模型接入说明

模型调用封装在 [llm.py](file:///Users/zhonglvshiqi/Desktop/code-demo/python-stu/python-agent/app/infrastructure/llm.py)。

这里使用的是 OpenAI 兼容客户端，所以理论上你可以替换成任何兼容 OpenAI API 的模型服务。

当前 `.env.example` 中给出的默认示例是：

```bash
OPENAI_BASE_URL=https://api.minimaxi.com/v1
OPENAI_MODEL=MiniMax-M2.7
```

另外，这里已经启用了：

```python
extra_body={"reasoning_split": True}
```

这样可以减少 MiniMax 把思考内容混进最终正文的情况，让 `Thought / Action` 更容易解析。

## 示例输出

程序运行后，输出大致如下：

```text
--- 循环 1 ---
模型输出:
Thought: 用户需要先查询北京天气，然后根据天气推荐景点。
Action: get_weather(city="北京")
Observation: 北京当前天气:Partly Cloudy ，气温22摄氏度
========================================

--- 循环 2 ---
模型输出:
Thought: 已获得天气信息，现在根据天气推荐景点。
Action: get_attraction(city="北京", weather="Partly Cloudy")
Observation: 根据今天北京的天气，为您推荐故宫、颐和园等景点。
========================================

--- 循环 3 ---
模型输出:
Thought: 已收集到足够信息，可以直接回答用户。
Action: Finish[根据查询结果，北京今天天气为多云，气温22摄氏度，推荐前往故宫或颐和园。]
```

## 适合谁

这个项目适合：

- 想理解 Agent 最小运行闭环的人
- 想学习工具调用型 LLM 应用结构的人
- 想做 Python Agent 入门练习的人

如果你的目标是生产级系统，这个 demo 还远远不够；但如果你的目标是把 Agent 的基本运行逻辑看清楚，它已经足够直观。
