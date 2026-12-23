"""FilesystemAdapter：certify() 的文件系统抽象，隔离读写与串行追加。"""
import hashlib
import os
import shutil
import time
from pathlib import Path


class FilesystemAdapter:
    def __init__(self, root):
        self.root = Path(root).resolve()

    def _resolve(self, rel):
        path = (self.root / rel).resolve()
        if not path.is_relative_to(self.root):
            raise ValueError("path escapes adapter root")
        return path

    def read_text(self, rel):
        return self._resolve(rel).read_text(encoding="utf-8")

    def write_text(self, rel, text):
        path = self._resolve(rel)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def sha256(self, rel):
        return hashlib.sha256(self._resolve(rel).read_bytes()).hexdigest()

    def list_files(self, rel="."):
        base = self._resolve(rel)
        return sorted(p.relative_to(self.root).as_posix() for p in base.rglob("*") if p.is_file())

    def copy_tree(self, src_rel, dst_rel, ignore=None):
        src = self._resolve(src_rel)
        dst = self._resolve(dst_rel)
        if dst.exists():
            shutil.rmtree(dst)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(src, dst, ignore=ignore)
        return dst

    def append_locked(self, rel, line):
        path = self._resolve(rel)
        path.parent.mkdir(parents=True, exist_ok=True)
        lock = path.with_suffix(".lock")
        fd = None
        for _ in range(200):
            try:
                fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                break
            except FileExistsError:
                time.sleep(0.01)
        if fd is None:
            raise RuntimeError("adapter lock timeout")
        try:
            with path.open("a", encoding="utf-8") as handle:
                handle.write(line.rstrip("\n") + "\n")
        finally:
            os.close(fd)
            lock.unlink(missing_ok=True)
