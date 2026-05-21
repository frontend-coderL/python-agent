"""项目入口文件，仅负责启动应用。"""

from app import run_demo
from app.config.env import load_env_file


def main() -> None:
    """启动旅行助手示例。"""

    load_env_file()
    run_demo()


if __name__ == "__main__":
    main()
