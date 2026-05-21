"""项目入口文件，仅负责启动应用。"""

from app import run_demo
from app.config.env import load_env_file


def main() -> None:
    """启动旅行助手示例。"""

    # 先加载本地 .env，后面的模型和工具才能读取到密钥配置。
    load_env_file()
    # 真正的应用执行逻辑放在 app 包里，main 只做启动入口。
    run_demo()


if __name__ == "__main__":
    main()
