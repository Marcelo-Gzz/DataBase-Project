#!/usr/bin/env python3

from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from typing import List, Optional

DATA_FILE = "data.db"


@dataclass
class Entry:
    key: str
    value: str


class InMemoryIndex:
    def __init__(self) -> None:
        self.entries: List[Entry] = []

    def set(self, key: str, value: str) -> None:
        for entry in self.entries:
            if entry.key == key:
                entry.value = value
                return
        self.entries.append(Entry(key, value))

    def get(self, key: str) -> Optional[str]:
        for entry in self.entries:
            if entry.key == key:
                return entry.value
        return None


def escape_field(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace("\t", "\\t")
        .replace("\n", "\\n")
        .replace("\r", "\\r")
    )


def unescape_field(text: str) -> str:
    result: List[str] = []
    i = 0

    while i < len(text):
        if text[i] == "\\" and i + 1 < len(text):
            next_char = text[i + 1]
            if next_char == "t":
                result.append("\t")
            elif next_char == "n":
                result.append("\n")
            elif next_char == "r":
                result.append("\r")
            elif next_char == "\\":
                result.append("\\")
            else:
                result.append(next_char)
            i += 2
        else:
            result.append(text[i])
            i += 1

    return "".join(result)


def append_set_record(file_path: str, key: str, value: str) -> None:
    record = f"SET\t{escape_field(key)}\t{escape_field(value)}\n"

    with open(file_path, "a", encoding="utf-8") as db_file:
        db_file.write(record)
        db_file.flush()
        os.fsync(db_file.fileno())


def replay_log(file_path: str, index: InMemoryIndex) -> None:
    if not os.path.exists(file_path):
        return

    with open(file_path, "r", encoding="utf-8") as db_file:
        for raw_line in db_file:
            line = raw_line.rstrip("\n")

            if not line:
                continue

            parts = line.split("\t", 2)
            if len(parts) != 3:
                continue

            command, raw_key, raw_value = parts
            if command != "SET":
                continue

            key = unescape_field(raw_key)
            value = unescape_field(raw_value)
            index.set(key, value)


def handle_command(line: str, index: InMemoryIndex) -> bool:
    stripped = line.strip()
    if not stripped:
        return True

    parts = stripped.split(maxsplit=2)
    command = parts[0].upper()

    if command == "SET":
        if len(parts) < 3:
            print("ERROR", flush=True)
            return True

        key = parts[1]
        value = parts[2]

        append_set_record(DATA_FILE, key, value)
        index.set(key, value)
        print("OK", flush=True)
        return True

    if command == "GET":
        if len(parts) != 2:
            print("ERROR", flush=True)
            return True

        key = parts[1]
        value = index.get(key)

        if value is None:
            print("NULL", flush=True)
        else:
            print(value, flush=True)
        return True

    if command == "EXIT":
        return False

    print("ERROR", flush=True)
    return True


def main() -> int:
    index = InMemoryIndex()
    replay_log(DATA_FILE, index)

    for line in sys.stdin:
        should_continue = handle_command(line, index)
        if not should_continue:
            break

    return 0


if __name__ == "__main__":
    raise SystemExit(main())