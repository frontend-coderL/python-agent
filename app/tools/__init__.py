"""存放提供给智能体调用的工具。

可以把这一层理解成 Agent 能直接按名字调用的“能力列表”。
它介于 Agent 和 infrastructure 之间：

- Agent 关心“调用哪个工具”
- infrastructure 关心“具体怎么访问外部服务”
"""
