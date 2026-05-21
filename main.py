"""应用启动入口。

这个文件位于项目最外层，负责启动整个 demo。
在当前 demo 里，它只做两件事：
1. 加载 `.env` 配置
2. 调用 `app` 暴露的应用入口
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
