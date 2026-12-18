# Tags: tag your notes, filter by tag, and count them

## What was the problem?

Think of a notebook where every note is a loose paper in one big pile. You can write notes and read them back. But you cannot sort them into groups. You cannot say "show me only the home ones". You cannot ask "how many papers are about work?"

People who keep lots of notes in the small command-line notebook (`notes`) were stuck with one long list.

## What changed?

Now you can stick little coloured labels, called **tags**, on your notes.

- When you add a note, you can add labels: `notes add "buy milk" --tag home --tag errands`. The note then shows up as `1 [ ] buy milk #home #errands`.
- You can ask to see only the notes with one label: `notes list --tag home`.
- You can ask for a count: `notes tags` prints lines like `home 2`, with the most-used label first.

The help text and the README were updated so people can find these new tricks.

## How do the pieces fit together?

Imagine a small post office.

- **The label desk** (`normalize_tag`) tidies every label before it goes on. It trims spaces, drops a leading `#`, and makes letters small. So `#Home` and `home` become the same label. It turns away empty labels and labels with spaces inside.
- **The sorting table** (`split_tags`) takes what you typed and splits it in two piles: the words of the note, and the labels. Labels can be anywhere in what you typed.
- **The filing clerk** (`add`) writes the note down with its tidy labels and skips any label it has already written.
- **The window** (`render`) shows the note with its labels after the text.
- **The filter** (`has_tag`) answers "does this note have this label?" for the `list --tag` command.
- **The counter** (`tag_counts`) walks past every note, tallies each label, and sorts the tally. Biggest first. If two tie, A comes before Z.

Old notes made before labels existed have no label slot at all. A helper (`tags_of`) treats "no slot" as "no labels", so old notes keep working and are never rewritten.

## How do we know it works?

The tests are little robot checkers that run the notebook the way a person would, then compare what came out with what should come out.

- Labels are tidied: `  #Home ` becomes `home`.
- Duplicates are dropped, and labels can come before the note text.
- The echo and the list show labels after the text.
- Bad labels (empty, with a space, just `#`, or `--tag` with nothing after it) give an error, and nothing is saved. If this failed, junk labels would end up in your notebook.
- Old notes without labels still show up and can be counted. If this failed, an old notebook would crash.
- `list --tag` ignores capital letters, includes finished notes, and shows nothing for an unknown label. A missing value or two `--tag` flags is an error.
- `notes tags` counts finished notes too, sorts correctly, and prints nothing when no labels exist.
- The help text mentions each new feature.

## For grown-ups

- `notes.py`: `normalize_tag`, `split_tags`, `tags_of`, `has_tag`, `tag_counts`; `add(notes, text, today=None, tags=())` now stores a `tags` list; `render` appends `#tag` words; `main` has a changed `add` and `list` branch and a new `tags` branch.
- Errors are `ValueError`s that `main` turns into exit code 1 without saving. `list` takes at most one `--tag`.
- Read-only commands (`list`, `tags`) return 0 before `save()`.
- `tests/test_notes.py`: new helpers `write_store` and `stored`. Tests include `test_bad_tags_are_errors_and_nothing_saved`, `test_old_notes_without_tags_load_and_list`, `test_list_filters_by_tag_case_insensitively`, `test_tag_counts_sorts_by_count_then_name`, `test_tags_command_prints_counts`.
- `README.md`: usage examples for tags.
- Three pull requests: #2 (add and render), #3 (list filter), #4 (tags command). The list filter needed one rework round.
- One difference from the plan: the plan said `normalize_tag` should give two messages (`a tag needs a name` and `bad tag: ...`). The merged code has one message, `invalid tag: ...`. The tests only check the exit code for these, so they pass either way.
