"""Conventional persistence controls for UIET continuity experiments.

These backends are deliberately ordinary storage mechanisms. They are
calibration controls for restart/removal experiments, not implementations
of storage-independent information existence.
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Mapping


class InMemoryControl:
    """Process-local mapping; a new instance starts empty."""

    def __init__(self) -> None:
        self._values: dict[str, str] = {}

    def write(self, values: Mapping[str, str]) -> None:
        self._values = dict(values)

    def read(self, identity: str) -> str | None:
        return self._values.get(identity)

    def clear(self) -> None:
        self._values.clear()


class JsonFileControl:
    """Mapping persisted in a JSON file."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def write(self, values: Mapping[str, str]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(dict(values), sort_keys=True),
            encoding="utf-8",
        )

    def read(self, identity: str) -> str | None:
        if not self.path.exists():
            return None
        values = json.loads(self.path.read_text(encoding="utf-8"))
        return values.get(identity)

    def clear(self) -> None:
        self.path.unlink(missing_ok=True)


class SQLiteControl:
    """Mapping persisted in a SQLite database."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.path) as connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS associations "
                "(identity TEXT PRIMARY KEY, information TEXT NOT NULL)"
            )

    def write(self, values: Mapping[str, str]) -> None:
        with sqlite3.connect(self.path) as connection:
            connection.executemany(
                "INSERT OR REPLACE INTO associations(identity, information) "
                "VALUES (?, ?)",
                list(values.items()),
            )

    def read(self, identity: str) -> str | None:
        if not self.path.exists():
            return None
        with sqlite3.connect(self.path) as connection:
            row = connection.execute(
                "SELECT information FROM associations WHERE identity = ?",
                (identity,),
            ).fetchone()
        return None if row is None else str(row[0])

    def clear(self) -> None:
        self.path.unlink(missing_ok=True)


class NoStateControl:
    """Negative control: accepts writes but deliberately retains no mapping."""

    def write(self, values: Mapping[str, str]) -> None:
        del values

    def read(self, identity: str) -> str | None:
        del identity
        return None

    def clear(self) -> None:
        return None
