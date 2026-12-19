import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from app import add_task, complete_task, load_tasks, main


class TaskTests(unittest.TestCase):
    def setUp(self):
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "tasks.json"

    def test_missing_file_is_empty(self):
        self.assertEqual(load_tasks(self.path), [])
        self.assertFalse(self.path.exists())

    def test_add_trims_titles_and_persists_unique_ids(self):
        first = add_task(self.path, "  Write tests  ")
        second = add_task(self.path, "Ship café CLI")
        self.assertEqual(first, {"id": 1, "title": "Write tests", "done": False})
        self.assertEqual(second["id"], 2)
        self.assertEqual(load_tasks(self.path), [first, second])

    def test_blank_title_does_not_create_file(self):
        with self.assertRaisesRegex(ValueError, "cannot be empty"):
            add_task(self.path, " \t ")
        self.assertFalse(self.path.exists())

    def test_completion_is_persistent_and_repeatable(self):
        add_task(self.path, "Write tests")
        add_task(self.path, "Review changes")
        complete_task(self.path, 1)
        complete_task(self.path, 1)
        tasks = load_tasks(self.path)
        self.assertTrue(tasks[0]["done"])
        self.assertFalse(tasks[1]["done"])

    def test_unknown_id_leaves_file_unchanged(self):
        add_task(self.path, "Keep this")
        before = self.path.read_bytes()
        with self.assertRaisesRegex(ValueError, "Task 99 not found"):
            complete_task(self.path, 99)
        self.assertEqual(self.path.read_bytes(), before)

    def test_cli_add_complete_and_list(self):
        output = io.StringIO()
        prefix = ["--file", str(self.path)]
        with redirect_stdout(output):
            self.assertEqual(main(prefix + ["add", "Write tests"]), 0)
            self.assertEqual(main(prefix + ["done", "1"]), 0)
            self.assertEqual(main(prefix + ["list"]), 0)
        self.assertEqual(
            output.getvalue(),
            "Added task 1\nCompleted task 1\n[x] 1: Write tests\n",
        )


if __name__ == "__main__":
    unittest.main()
