import json
import tempfile
import unittest
from pathlib import Path

from src.jsondiff import main


class CliTests(unittest.TestCase):
    def _write(self, directory: str, name: str, payload: object) -> str:
        path = Path(directory) / name
        path.write_text(json.dumps(payload), encoding="utf-8")
        return str(path)

    def test_identical_files_exit_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            left = self._write(tmp, "a.json", {"a": 1})
            right = self._write(tmp, "b.json", {"a": 1})
            self.assertEqual(main([left, right]), 0)

    def test_differences_exit_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            left = self._write(tmp, "a.json", {"a": 1})
            right = self._write(tmp, "b.json", {"a": 2})
            self.assertEqual(main([left, right]), 1)

    def test_missing_file_exit_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            left = self._write(tmp, "a.json", {"a": 1})
            missing = str(Path(tmp) / "missing.json")
            self.assertEqual(main([left, missing]), 2)

    def test_ignore_keys_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            left = self._write(tmp, "a.json", {"a": 1, "ts": 1})
            right = self._write(tmp, "b.json", {"a": 1, "ts": 2})
            self.assertEqual(main([left, right, "--ignore-keys", "ts"]), 0)


if __name__ == "__main__":
    unittest.main()
