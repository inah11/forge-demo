#!/usr/bin/env python3
"""notes: a tiny command-line notebook. Notes live in one JSON file (NOTES_FILE, default ~/.notes.json).

  notes add "buy milk"     add a note
  notes list               list notes, oldest first
  notes done 2             mark note 2 done
  notes rm 2               delete note 2
"""
import json
import os
import sys
from datetime import date
from pathlib import Path


def store_path():
    return Path(os.environ.get("NOTES_FILE", Path.home() / ".notes.json"))


def load():
    p = store_path()
    return json.loads(p.read_text()) if p.exists() else []


def save(notes):
    store_path().write_text(json.dumps(notes, indent=2))


def add(notes, text, today=None):
    if not text.strip():
        raise ValueError("a note needs some text")
    note = {"id": max((n["id"] for n in notes), default=0) + 1, "text": text.strip(),
            "created": (today or date.today()).isoformat(), "done": False}
    notes.append(note)
    return note


def find(notes, note_id):
    for n in notes:
        if n["id"] == note_id:
            return n
    raise KeyError(f"no note {note_id}")


def render(note):
    return f"{note['id']:>3} [{'x' if note['done'] else ' '}] {note['text']}"


def main(argv):
    if not argv:
        print(__doc__.strip())
        return 0
    cmd, args = argv[0], argv[1:]
    notes = load()
    try:
        if cmd == "add":
            print(render(add(notes, " ".join(args))))
        elif cmd == "list":
            for n in notes:
                print(render(n))
            return 0
        elif cmd == "done":
            find(notes, int(args[0]))["done"] = True
        elif cmd == "rm":
            notes.remove(find(notes, int(args[0])))
        else:
            print(f"unknown command: {cmd}", file=sys.stderr)
            return 2
    except (ValueError, KeyError, IndexError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    save(notes)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
