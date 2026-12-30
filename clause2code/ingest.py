"""Input ingestion with strict ground-truth isolation checks."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

POLICY_EXTENSIONS = {".md", ".txt"}
CODE_EXTENSIONS = {".py"}
IGNORED_DIRS = {"__pycache__", ".git", ".venv", "venv", ".pytest_cache", ".blackboard", "node_modules"}


@dataclass(frozen=True)
class SourceFile:
    name: str
    rel_path: str
    abs_path: Path
    text: str
    lines: list[str]

    def numbered_text(self) -> str:
        return "\n".join(f"{idx:4d}: {line}" for idx, line in enumerate(self.lines, start=1))


def _assert_not_ground_truth(path: Path) -> None:
    lowered = path.name.lower()
    if "ground_truth" in lowered:
        raise ValueError(
            f"Input isolation violation: refusing to ingest evaluation answer key '{path}'."
        )


def load_policy_documents(policy_dir: Path) -> list[SourceFile]:
    root = policy_dir.resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Policy directory not found: {root}")
    docs: list[SourceFile] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or any(p in IGNORED_DIRS for p in path.parts):
            continue
        _assert_not_ground_truth(path)
        if path.suffix.lower() not in POLICY_EXTENSIONS:
            continue
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(root).as_posix()
        docs.append(
            SourceFile(
                name=path.name,
                rel_path=rel,
                abs_path=path,
                text=text,
                lines=text.splitlines(),
            )
        )
    if not docs:
        raise ValueError(f"No policy documents ({POLICY_EXTENSIONS}) found in {root}")
    return docs


def load_repo_files(repo_dir: Path) -> list[SourceFile]:
    root = repo_dir.resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Repository directory not found: {root}")
    files: list[SourceFile] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or any(p in IGNORED_DIRS for p in path.parts):
            continue
        _assert_not_ground_truth(path)
        if path.suffix.lower() not in CODE_EXTENSIONS:
            continue
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(root).as_posix()
        files.append(
            SourceFile(
                name=path.name,
                rel_path=rel,
                abs_path=path,
                text=text,
                lines=text.splitlines(),
            )
        )
    if not files:
        raise ValueError(f"No Python source files ({CODE_EXTENSIONS}) found in {root}")
    return files
