"""Common logging helpers for Engineering Analytics."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Iterable


def _timestamp() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


@dataclass
class EngineeringLogger:
    engine_id: str = "ECR"
    entries: list[dict[str, str]] = field(default_factory=list)

    def _emit(self, level: str, message: str) -> None:
        stamp = _timestamp()
        self.entries.append({"timestamp": stamp, "level": level, "message": message})
        print(f"[{level}] {stamp} {self.engine_id} {message}")

    def info(self, message: str) -> None:
        self._emit("INFO", message)

    def warning(self, message: str) -> None:
        self._emit("WARNING", message)

    def error(self, message: str) -> None:
        self._emit("ERROR", message)

    def summary(self, message: str) -> None:
        self._emit("SUMMARY", message)

    def execution_time(self, elapsed_seconds: float) -> None:
        self.info(f"Execution Time: {elapsed_seconds:.3f}s")

    def extend(self, messages: Iterable[tuple[str, str]]) -> None:
        for level, message in messages:
            self._emit(level, message)
