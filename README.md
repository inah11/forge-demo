# forge-demo

A tiny command-line notebook, used to demonstrate [forge](https://github.com/inah11/forge): its issues are planned and built by forge's agents, and every change is reviewed and merged by a person.

```
python3 notes.py add "buy milk"
python3 notes.py add "buy milk" --tag home --tag errands
python3 notes.py list
python3 notes.py list --tag home
python3 notes.py tags
python3 notes.py done 1
```

Notes are kept in `~/.notes.json` (or `NOTES_FILE`). Standard library only.

Tests: `python3 -m unittest discover -s tests`
