"""封装本地 `.env` 文件加载逻辑。

这个文件做的是一件很基础但很重要的事：
把 `.env` 里的配置读出来，放进 `os.environ`，让后面的模型和工具都能读取。

这里故意没有引入额外第三方库，而是手写了一个最小可读版本，
方便第一次学习 Python 项目结构的人理解“环境变量加载”到底在做什么。
"""

from __future__ import annotations

import os
from pathlib import Path


def load_env_file(env_path: str = ".env") -> None:
    """从 .env 文件加载环境变量，已存在的变量不会被覆盖。"""

    # `Path(env_path)` 来自 `pathlib`，它比直接拼字符串路径更现代一些，
    # 可读性也更好。可以把它理解成“面向对象的路径写法”。
    file_path = Path(env_path)
    if not file_path.exists():
        # 如果本地没有 `.env`，这里直接返回，不报错。
        # 这样做是为了允许使用系统环境变量或暂未配置本地文件的场景。
        return

    # 这里自己实现了一个最小版 .env 解析，目的是少依赖、方便学习。
    for raw_line in file_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            # 跳过空行、注释行和不合法行。
            continue

        # `split("=", 1)` 里的 `1` 表示只切一次。
        # 这样即使 value 里本身还有 `=`，也不会被错误地继续拆开。
        key, value = line.split("=", 1)
        key = key.strip()
        # 这里顺手去掉了包裹在值外面的单双引号，兼容更常见的 `.env` 写法。
        value = value.strip().strip('"').strip("'")
        # 如果系统环境里已经有同名变量，就保留原值，不覆盖。
        if key and key not in os.environ:
            os.environ[key] = value
