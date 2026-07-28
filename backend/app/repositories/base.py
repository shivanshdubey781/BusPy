import json
import logging
from pathlib import Path
from typing import Any


logger = logging.getLogger(__name__)


class MissingJSONError(FileNotFoundError):
    def __init__(self, path: Path) -> None:
        super().__init__(f"Missing JSON file: {path}")
        self.path = path


class InvalidJSONError(ValueError):
    def __init__(self, path: Path, message: str) -> None:
        super().__init__(f"Invalid JSON file: {path}: {message}")
        self.path = path


class JSONRepository:
    def __init__(self, project_root: Path | None = None) -> None:
        self.project_root = project_root or Path(__file__).resolve().parents[3]

    def read_json(self, relative_path: str) -> Any:
        path = self.project_root / relative_path
        logger.info("Repository Read: %s", path)
        if not path.exists():
            logger.error("Missing JSON: %s", path)
            raise MissingJSONError(path)
        try:
            with path.open("r", encoding="utf-8") as file:
                return json.load(file)
        except json.JSONDecodeError as exc:
            logger.error("Validation Failure: invalid JSON at %s", path)
            raise InvalidJSONError(path, exc.msg) from exc
