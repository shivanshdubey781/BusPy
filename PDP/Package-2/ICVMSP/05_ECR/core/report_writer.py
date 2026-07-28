"""Centralized report writing for Markdown and future formats."""

from __future__ import annotations

from pathlib import Path
from typing import Any


def markdown_table(headers: list[str], rows: list[list[Any]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join("" if cell is None else str(cell) for cell in row) + " |")
    return "\n".join(lines)


class ReportWriter:
    def write_markdown(self, path: str | Path, content: str) -> None:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def write(self, path: str | Path, content: str, format: str = "markdown") -> None:
        if format.lower() != "markdown":
            raise ValueError(f"Unsupported report format: {format}")
        self.write_markdown(path, content)
