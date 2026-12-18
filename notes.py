#!/usr/bin/env python3
"""notes: a tiny command-line notebook. Notes live in one JSON file (NOTES_FILE, default ~/.notes.json).

  notes add "buy milk" --tag home   add a note, optionally tagged (repeat --tag)
  notes list               list notes, oldest first
  notes list --tag home     list only notes tagged home
  notes done 2             mark note 2 done
  notes rm 2               delete note 2
  notes tags                count notes per tag, most used first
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


def normalize_tag(raw):
    tag = raw.strip().lstrip("#").lower()
    if not tag or any(c.isspace() for c in tag):
        raise ValueError(f"invalid tag: {raw!r}")
    return tag


def split_tags(args):
    rest, raw = [], []
    i = 0
    while i < len(args):
        if args[i] == "--tag":
            if i + 1 >= len(args):
                raise ValueError("--tag needs a value")
            raw.append(args[i + 1])
            i += 2
        else:
            rest.append(args[i])
            i += 1
    return rest, raw


def tags_of(note):
    return note.get("tags", [])


def has_tag(note, tag):
    return tag in tags_of(note)


def tag_counts(notes):
    counts = {}
    for n in notes:
        for tag in set(tags_of(n)):
            counts[tag] = counts.get(tag, 0) + 1
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))


def add(notes, text, today=None, tags=()):
    if not text.strip():
        raise ValueError("a note needs some text")
    normalized = list(dict.fromkeys(normalize_tag(t) for t in tags))
    note = {"id": max((n["id"] for n in notes), default=0) + 1, "text": text.strip(),
            "created": (today or date.today()).isoformat(), "done": False, "tags": normalized}
    notes.append(note)
    return note


def find(notes, note_id):
    for n in notes:
        if n["id"] == note_id:
            return n
    raise KeyError(f"no note {note_id}")


def render(note):
    line = f"{note['id']:>3} [{'x' if note['done'] else ' '}] {note['text']}"
    tags = tags_of(note)
    return line + (" " + " ".join("#" + t for t in tags) if tags else "")


def main(argv):
    if not argv:
        print(__doc__.strip())
        return 0
    cmd, args = argv[0], argv[1:]
    notes = load()
    try:
        if cmd == "add":
            rest, raw = split_tags(args)
            print(render(add(notes, " ".join(rest), tags=raw)))
        elif cmd == "list":
            _, raw = split_tags(args)
            if len(raw) > 1:
                raise ValueError("list takes at most one --tag")
            wanted = normalize_tag(raw[0]) if raw else None
            for n in notes:
                if wanted is None or has_tag(n, wanted):
                    print(render(n))
            return 0
        elif cmd == "tags":
            for tag, count in tag_counts(notes):
                print(f"{tag} {count}")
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
