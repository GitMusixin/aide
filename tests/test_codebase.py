"""Tests for codebase scanning and operations."""

import tempfile
from pathlib import Path

from aide.core.codebase import Codebase


def test_scan_files():
    with tempfile.TemporaryDirectory() as tmpdir:
        (Path(tmpdir) / "main.py").write_text("print('hello')\n")
        (Path(tmpdir) / "utils.py").write_text("def helper(): pass\n")
        (Path(tmpdir) / ".git").mkdir()

        repo = Codebase(tmpdir)
        assert len(repo.files) == 2
        assert "main.py" in repo.files
        assert repo.files["main.py"].language == "python"


def test_read_write():
    with tempfile.TemporaryDirectory() as tmpdir:
        repo = Codebase(tmpdir)
        repo.write("new.py", "x = 42\n")
        assert repo.read("new.py") == "x = 42\n"
        assert "new.py" in repo.files


def test_search():
    with tempfile.TemporaryDirectory() as tmpdir:
        (Path(tmpdir) / "app.py").write_text("def login(): pass\ndef logout(): pass\n")
        repo = Codebase(tmpdir)
        results = repo.search("login")
        assert len(results) > 0
        assert results[0]["file"] == "app.py"


def test_tree():
    with tempfile.TemporaryDirectory() as tmpdir:
        (Path(tmpdir) / "src").mkdir()
        (Path(tmpdir) / "src" / "main.py").write_text("x = 1\n")
        repo = Codebase(tmpdir)
        tree = repo.tree()
        assert "main.py" in tree


def test_ignore_dirs():
    with tempfile.TemporaryDirectory() as tmpdir:
        venv = Path(tmpdir) / ".venv"
        venv.mkdir()
        (venv / "lib.py").write_text("ignored\n")
        (Path(tmpdir) / "app.py").write_text("real\n")

        repo = Codebase(tmpdir)
        assert len(repo.files) == 1
        assert "app.py" in repo.files
