"""Codebase representation with file tree, symbols, and dependencies."""

from __future__ import annotations

import hashlib
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

IGNORE_DIRS = {
    ".git", "__pycache__", "node_modules", ".venv", "venv",
    "dist", "build", ".mypy_cache", ".ruff_cache", ".pytest_cache",
    ".idea", ".vscode", "target",
}

CODE_EXTENSIONS = {
    ".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".go", ".rs",
    ".rb", ".cpp", ".c", ".h", ".hpp", ".cs", ".swift", ".kt",
    ".scala", ".sh", ".bash", ".sql", ".yaml", ".yml", ".json",
    ".toml", ".md", ".rst", ".html", ".css", ".scss",
}


@dataclass
class FileNode:
    """Represents a file in the codebase."""

    path: Path
    relative_path: str
    language: str
    size: int
    content_hash: str
    content: str = ""
    lines: int = 0

    @property
    def extension(self) -> str:
        return self.path.suffix


@dataclass
class Codebase:
    """Represents a codebase with file tree and code intelligence."""

    root: Path
    files: dict[str, FileNode] = field(default_factory=dict)
    _loaded: bool = False

    def __init__(self, path: str | Path):
        self.root = Path(path).resolve()
        self.files = {}
        if self.root.exists():
            self._scan()

    def _scan(self) -> None:
        """Scan the codebase and build the file index."""
        for p in self.root.rglob("*"):
            if p.is_file() and not self._should_ignore(p):
                rel = str(p.relative_to(self.root))
                ext = p.suffix.lower()
                if ext in CODE_EXTENSIONS:
                    try:
                        content = p.read_text(errors="replace")
                        self.files[rel] = FileNode(
                            path=p,
                            relative_path=rel,
                            language=self._detect_language(ext),
                            size=p.stat().st_size,
                            content_hash=hashlib.md5(content.encode()).hexdigest()[:8],
                            content=content,
                            lines=len(content.splitlines()),
                        )
                    except Exception as e:
                        logger.debug("Skip %s: %s", rel, e)
        logger.info("Scanned %d files in %s", len(self.files), self.root)

    def _should_ignore(self, path: Path) -> bool:
        parts = path.relative_to(self.root).parts
        return any(p in IGNORE_DIRS for p in parts)

    def get_file(self, rel_path: str) -> FileNode | None:
        return self.files.get(rel_path)

    def read(self, rel_path: str) -> str:
        f = self.files.get(rel_path)
        return f.content if f else ""

    def write(self, rel_path: str, content: str) -> None:
        full = self.root / rel_path
        full.parent.mkdir(parents=True, exist_ok=True)
        full.write_text(content)
        self.files[rel_path] = FileNode(
            path=full,
            relative_path=rel_path,
            language=self._detect_language(full.suffix),
            size=len(content),
            content_hash=hashlib.md5(content.encode()).hexdigest()[:8],
            content=content,
            lines=len(content.splitlines()),
        )

    def search(self, query: str, max_results: int = 20) -> list[dict[str, Any]]:
        """Search for text across all files."""
        results = []
        for rel, f in self.files.items():
            if query.lower() in f.content.lower():
                matches = []
                for i, line in enumerate(f.content.splitlines(), 1):
                    if query.lower() in line.lower():
                        matches.append({"line": i, "text": line.strip()})
                        if len(matches) >= 3:
                            break
                results.append({"file": rel, "matches": matches})
                if len(results) >= max_results:
                    break
        return results

    def tree(self, max_depth: int = 3) -> str:
        """Generate a tree representation of the codebase."""
        lines = [str(self.root.name) + "/"]
        self._tree_recursive(self.root, "", max_depth, 0, lines)
        return "\n".join(lines)

    def _tree_recursive(
        self, directory: Path, prefix: str, max_depth: int, depth: int, lines: list[str]
    ) -> None:
        if depth >= max_depth:
            return
        entries = sorted(directory.iterdir(), key=lambda p: (not p.is_dir(), p.name))
        entries = [e for e in entries if not self._should_ignore(e)]
        for i, entry in enumerate(entries):
            is_last = i == len(entries) - 1
            connector = "└── " if is_last else "├── "
            if entry.is_dir():
                lines.append(f"{prefix}{connector}{entry.name}/")
                extension = "    " if is_last else "│   "
                self._tree_recursive(entry, prefix + extension, max_depth, depth + 1, lines)
            elif entry.suffix in CODE_EXTENSIONS:
                lines.append(f"{prefix}{connector}{entry.name}")

    @staticmethod
    def _detect_language(ext: str) -> str:
        mapping = {
            ".py": "python", ".js": "javascript", ".ts": "typescript",
            ".tsx": "typescriptreact", ".jsx": "javascriptreact",
            ".java": "java", ".go": "go", ".rs": "rust", ".rb": "ruby",
            ".cpp": "cpp", ".c": "c", ".cs": "csharp", ".kt": "kotlin",
            ".swift": "swift", ".sh": "bash", ".sql": "sql",
            ".yaml": "yaml", ".yml": "yaml", ".json": "json",
            ".toml": "toml", ".md": "markdown", ".html": "html",
            ".css": "css", ".scss": "scss",
        }
        return mapping.get(ext, "text")
