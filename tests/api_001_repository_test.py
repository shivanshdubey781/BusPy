import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.repositories.base import JSONRepository, MissingJSONError


def test_repository_reads_json(tmp_path: Path) -> None:
    payload_path = tmp_path / "sample.json"
    payload_path.write_text(json.dumps({"status": "ok"}), encoding="utf-8")

    repository = JSONRepository(project_root=tmp_path)

    assert repository.read_json("sample.json") == {"status": "ok"}


def test_repository_raises_for_missing_json(tmp_path: Path) -> None:
    repository = JSONRepository(project_root=tmp_path)

    with pytest.raises(MissingJSONError):
        repository.read_json("missing.json")
