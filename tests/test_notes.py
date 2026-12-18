import contextlib
import io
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


if __name__ == "__main__":
    unittest.main()
