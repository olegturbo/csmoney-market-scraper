import json
import logging
from pathlib import Path
from typing import Any, Iterable, Iterator

logger = logging.getLogger(__name__)


class JsonlStorage:
    """Append-only JSONL file: one JSON object per line."""

    def __init__(self, path: Path):
        self.path = Path(path)

    def reset(self) -> None:
        """Create the parent folder and truncate the file."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text("", encoding="utf-8")

    def write_many(self, items: Iterable[dict[str, Any]]) -> int:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        count = 0
        with self.path.open("a", encoding="utf-8") as file:
            for item in items:
                file.write(json.dumps(item, ensure_ascii=False) + "\n")
                count += 1
        return count

    def read(self) -> Iterator[dict[str, Any]]:
        if not self.path.exists():
            logger.warning("File %s does not exist, nothing to read", self.path)
            return

        with self.path.open("r", encoding="utf-8") as file:
            for line_no, line in enumerate(file, start=1):
                line = line.strip()
                if not line:
                    continue
                try:
                    yield json.loads(line)
                except json.JSONDecodeError as e:
                    logger.error("%s:%d invalid JSON: %s", self.path.name, line_no, e)
