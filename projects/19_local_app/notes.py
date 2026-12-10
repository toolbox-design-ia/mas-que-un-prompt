"""Persistence layer of the notes app (chapter 19): no web code in here.

The notes live in a JSON file, so they survive restarts of the server.
Writes go to a temporary file first and then replace the old one, and a
lock keeps two requests from writing at the same time.
"""
import json
import os
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path

MAX_TEXT_LENGTH = 2000


class NotFound(Exception):
    """There is no note with that id."""


class NoteStore:
    def __init__(self, path):
        self.path = Path(path)
        self._lock = threading.Lock()

    def _read(self):
        # No file yet means no notes: the app starts clean the first time
        if not self.path.exists():
            return []
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _write(self, notes):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_name(self.path.name + ".tmp")
        temp.write_text(json.dumps(notes, ensure_ascii=False, indent=2),
                        encoding="utf-8")
        os.replace(temp, self.path)

    def list(self):
        # Newest first
        with self._lock:
            return list(reversed(self._read()))

    def add(self, text):
        note = {
            "id": uuid.uuid4().hex[:8],
            "text": text,
            "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        with self._lock:
            notes = self._read()
            notes.append(note)
            self._write(notes)
        return note

    def delete(self, note_id):
        with self._lock:
            notes = self._read()
            remaining = [n for n in notes if n["id"] != note_id]
            if len(remaining) == len(notes):
                raise NotFound(note_id)
            self._write(remaining)
