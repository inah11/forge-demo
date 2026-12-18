import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import notes  # noqa: E402


class NotesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        os.environ["NOTES_FILE"] = str(Path(self.tmp.name) / "notes.json")

    def run_cli(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = notes.main(list(argv))
        return code, out.getvalue()

    def write_store(self, data):
        Path(os.environ["NOTES_FILE"]).write_text(json.dumps(data))

    def stored(self):
        return json.loads(Path(os.environ["NOTES_FILE"]).read_text())

    def test_normalize_tag_strips_space_hash_and_case(self):
        self.assertEqual(notes.normalize_tag("  #Home "), "home")

    def test_add_stores_lowercased_deduplicated_tags(self):
        code, _ = self.run_cli("add", "buy", "milk", "--tag", "Home", "--tag", "errands", "--tag", "HOME")
        self.assertEqual(code, 0)
        self.assertEqual(self.stored()[0]["text"], "buy milk")
        self.assertEqual(self.stored()[0]["tags"], ["home", "errands"])

    def test_tag_may_come_before_text(self):
        self.run_cli("add", "--tag", "home", "buy", "milk")
        self.assertEqual(self.stored()[0]["text"], "buy milk")
        self.assertEqual(self.stored()[0]["tags"], ["home"])

    def test_add_echoes_tags(self):
        self.assertEqual(self.run_cli("add", "buy milk", "--tag", "home", "--tag", "errands"),
                         (0, "  1 [ ] buy milk #home #errands\n"))

    def test_list_shows_tags_after_text(self):
        self.run_cli("add", "buy milk", "--tag", "home", "--tag", "errands")
        self.run_cli("add", "call mum")
        self.assertEqual(self.run_cli("list")[1].splitlines(),
                         ["  1 [ ] buy milk #home #errands", "  2 [ ] call mum"])

    def test_bad_tags_are_errors_and_nothing_saved(self):
        self.assertEqual(self.run_cli("add", "x", "--tag", "")[0], 1)
        self.assertEqual(self.run_cli("add", "x", "--tag", "a b")[0], 1)
        self.assertEqual(self.run_cli("add", "x", "--tag", "#")[0], 1)
        code, out = self.run_cli("add", "x", "--tag")
        self.assertEqual(code, 1)
        self.assertIn("--tag needs a value", out)
        self.assertEqual(self.run_cli("list"), (0, ""))

    def test_old_notes_without_tags_load_and_list(self):
        self.write_store([{"id": 1, "text": "old", "created": "2026-01-01", "done": False}])
        self.assertEqual(self.run_cli("list")[1].splitlines(), ["  1 [ ] old"])
        self.assertEqual(self.run_cli("add", "new", "--tag", "home")[0], 0)
        self.assertEqual(self.run_cli("list")[1].splitlines(), ["  1 [ ] old", "  2 [ ] new #home"])
        self.assertNotIn("tags", self.stored()[0])

    def test_usage_mentions_tag_on_add(self):
        self.assertIn("--tag", self.run_cli()[1])

    def test_usage_mentions_list_tag(self):
        self.assertIn("list --tag", self.run_cli()[1])

    def test_add_numbers_notes_and_keeps_them(self):
        self.run_cli("add", "buy", "milk")
        self.run_cli("add", "call mum")
        code, out = self.run_cli("list")
        self.assertEqual(code, 0)
        self.assertEqual(out.splitlines(), ["  1 [ ] buy milk", "  2 [ ] call mum"])

    def test_done_and_rm(self):
        self.run_cli("add", "a"); self.run_cli("add", "b")
        self.run_cli("done", "1"); self.run_cli("rm", "2")
        self.assertEqual(self.run_cli("list")[1].splitlines(), ["  1 [x] a"])

    def test_empty_note_and_unknown_id_are_errors(self):
        self.assertEqual(self.run_cli("add", "  ")[0], 1)
        self.assertEqual(self.run_cli("done", "9")[0], 1)

    def test_add_records_the_day(self):
        n = notes.add([], "x", today=date(2026, 1, 2))
        self.assertEqual(n["created"], "2026-01-02")

    def test_has_tag_handles_old_notes(self):
        self.assertIs(notes.has_tag({"id": 1, "text": "a", "created": "2026-01-01", "done": False}, "home"), False)
        self.assertIs(notes.has_tag({"tags": ["home"]}, "home"), True)

    def test_list_filters_by_tag_case_insensitively(self):
        self.run_cli("add", "a", "--tag", "home")
        self.run_cli("add", "b", "--tag", "work")
        self.run_cli("add", "c", "--tag", "Home", "--tag", "x")
        self.assertEqual(self.run_cli("list", "--tag", "HOME")[1].splitlines(),
                         ["  1 [ ] a #home", "  3 [ ] c #home #x"])

    def test_list_filter_includes_done_notes(self):
        self.run_cli("add", "a", "--tag", "home")
        self.run_cli("add", "b")
        self.run_cli("done", "1")
        self.assertEqual(self.run_cli("list", "--tag", "home")[1].splitlines(), ["  1 [x] a #home"])

    def test_list_unknown_tag_lists_nothing(self):
        self.run_cli("add", "a", "--tag", "home")
        self.assertEqual(self.run_cli("list", "--tag", "nope"), (0, ""))

    def test_list_tag_errors(self):
        code, out = self.run_cli("list", "--tag")
        self.assertEqual(code, 1)
        self.assertIn("--tag needs a value", out)
        self.assertEqual(self.run_cli("list", "--tag", "a", "--tag", "b")[0], 1)

    def test_filter_old_notes_without_tags(self):
        self.write_store([{"id": 1, "text": "old", "created": "2026-01-01", "done": False}])
        self.assertEqual(self.run_cli("list", "--tag", "home"), (0, ""))

    def test_tag_counts_sorts_by_count_then_name(self):
        self.assertEqual(notes.tag_counts([{'tags': ['b']}, {'tags': ['a']}, {'tags': ['b', 'c']}, {}]),
                         [('b', 2), ('a', 1), ('c', 1)])

    def test_tags_command_prints_counts(self):
        self.run_cli("add", "a", "--tag", "home", "--tag", "errands")
        self.run_cli("add", "b", "--tag", "home")
        self.run_cli("add", "c", "--tag", "work")
        self.run_cli("add", "d", "--tag", "Errands")
        self.assertEqual(self.run_cli("tags"), (0, 'errands 2\nhome 2\nwork 1\n'))

    def test_tags_counts_done_notes(self):
        self.run_cli("add", "a", "--tag", "home")
        self.run_cli("add", "b", "--tag", "home")
        self.run_cli("done", "1")
        self.assertEqual(self.run_cli("tags"), (0, 'home 2\n'))

    def test_tags_with_no_tags_prints_nothing(self):
        self.assertEqual(self.run_cli("tags"), (0, ''))
        self.run_cli("add", "untagged")
        self.assertEqual(self.run_cli("tags"), (0, ''))

    def test_tags_with_old_notes(self):
        self.write_store([{'id': 1, 'text': 'old', 'created': '2026-01-01', 'done': False}])
        self.run_cli('add', 'new', '--tag', 'home')
        self.assertEqual(self.run_cli('tags'), (0, 'home 1\n'))

    def test_usage_mentions_tags_command(self):
        self.assertIn('notes tags', self.run_cli()[1])


if __name__ == "__main__":
    unittest.main()
