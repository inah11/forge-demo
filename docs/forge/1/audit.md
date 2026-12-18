# forge audit — 1: Tags: tag notes, filter the list by tag, count notes per tag

generated 2026-12-18T16:05:31Z by forge; every commit below was made by the owner, agents only proposed diffs.

## refinement
- rounds: 1; verdict READY; accepted 2026-12-18T15:48:34Z
- Q1 (tech-lead): What should happen with an empty or whitespace-only tag (`--tag ""`), a tag containing spaces, a tag with a leading `#`, and `--tag` given with no value: reject with exit 1 like an empty note text (see `add` in notes.py:29-31), or store as given? — open
- Q2 (tech-lead): Does `notes add` echo the new note with its tags? It prints `render(note)` today (notes.py:57), and criterion 2 only mentions `list`. — open
- Q3 (tech-lead): Do `notes tags` counts include notes marked done? What does `notes tags` print, and which exit code does it return, when no note has tags? — open
- Q4 (tech-lead): Is `notes list --tag` with a missing value an error (exit 1 with a message) or ignored? Can `--tag` appear before the note text in `add`, or only after it? — open

## plan
- status approved; 3 subtask(s); 0 extension(s) after merge

## subtasks (plan order)
### 1--tags-on-add-and-render
- goal: `add` accepts repeatable `--tag` anywhere in its args, validates, lower-cases and de-duplicates tags, and stores them. render() appends ' #t1 #t2' for tagged notes. Old notes without a 'tags' field still load and list.
- complexity medium; models sonnet; rework rounds 0; red rounds 0; notional cost $0.48
- outcome: approved; verdict trail: APPROVE → human_approved
- PR: https[:]//github.com/inah11/forge-demo/pull/2 (merged)

### 1--list-filter-by-tag
- goal: `list --tag X` prints only notes that have the normalized tag X, including done notes and notes from old files. An unknown tag prints nothing and exits 0. A missing value or repeated --tag exits 1.
- complexity low; models haiku, sonnet; rework rounds 1; red rounds 0; notional cost $0.34
- outcome: approved; verdict trail: REJECT → APPROVE → human_approved
- PR: https[:]//github.com/inah11/forge-demo/pull/3 (merged)

### 1--tags-command
- goal: `notes tags` prints '< tag> < count>' lines, sorted by count descending and then alphabetically, counting done and old notes. It prints nothing (exit 0) when there are no tags. README documents tags.
- complexity low; models haiku; rework rounds 0; red rounds 0; notional cost $0.07
- outcome: approved; verdict trail: APPROVE → human_approved
- PR: https[:]//github.com/inah11/forge-demo/pull/4 (merged)

## totals
- subtasks 3; notional agent spend $0.89 (API-equivalent; the owner ran on a subscription)
- false accepts: 0
- owner rejects: 0