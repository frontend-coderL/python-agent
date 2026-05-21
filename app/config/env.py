"""封装本地 .env 文件加载逻辑。"""

from __future__ import annotations

import os
from pathlib import Path


def load_env_file(env_path: str = ".env") -> None:
    """从 .env 文件加载环境变量，已存在的变量不会被覆盖。"""

    file_path = Path(env_path)
    if not file_path.exists():
        return

    # 这里自己实现了一个最小版 .env 解析，目的是少依赖、方便学习。
    for raw_line in file_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        # 如果系统环境里已经有同名变量，就保留原值，不覆盖。
        if key and key not in os.environ:
            os.environ[key] = value
