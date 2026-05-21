"""项目入口文件，仅负责启动应用。

推荐把这个文件当成“应用启动开关”来看。
它不负责业务推理，也不负责工具调用，只做两件事：

1. 先加载 `.env`，把密钥和模型配置放进环境变量
2. 再把控制权交给 `app` 包里的真正应用入口

这样做的好处是职责清晰：
- `main.py` 只负责启动
- `app/` 目录负责真正的业务逻辑
"""

from app import run_demo
from app.config.env import load_env_file


def main() -> None:
    """启动旅行助手示例。"""

    # 先加载本地 .env，后面的模型和工具才能读取到密钥配置。
    load_env_file()
    # 真正的应用执行逻辑放在 app 包里，main 只做启动入口。
    run_demo()


if __name__ == "__main__":
    # `if __name__ == "__main__":` 是 Python 里非常常见的入口写法。
    # 只有当你直接执行 `python main.py` 时，这里的代码才会运行。
    # 如果这个文件只是被别的模块 `import`，这里就不会执行。
    main()
