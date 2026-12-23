"""让项目本地 .deps/ 中的 pytest 可被 `python -m pytest` 直接发现（可选引导）。

克隆后若已通过 pip 安装 pytest，本文件无副作用；可安全删除。
"""
from pathlib import Path
import sys

_local_deps = str(Path(__file__).resolve().parent / ".deps")
if Path(_local_deps).is_dir() and _local_deps not in sys.path:
    sys.path.insert(0, _local_deps)
