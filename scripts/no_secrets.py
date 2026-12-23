"""独立 no-secrets / 无绝对路径 / 无大文件检查，供 CI 调用。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_phase import check_hygiene


def main():
    ok = check_hygiene()
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
