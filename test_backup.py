import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import backup


class BackupTests(unittest.TestCase):
    def test_import_does_not_create_backup(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                [sys.executable, "-c", "import backup"],
                cwd=directory,
                env={**os.environ, "PYTHONPATH": str(Path(__file__).parent.resolve())},
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse((Path(directory) / "backup").exists())

    def test_backup_copies_files_and_can_run_again(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "example.txt"
            source.write_text("original")
            (root / "folder").mkdir()
            with patch("backup.Path.cwd", return_value=root):
                backup.main()
                self.assertEqual(source.read_text(), "original")
                self.assertEqual((root / "backup" / source.name).read_text(), "original")
                self.assertFalse((root / "backup" / "folder").exists())
                source.write_text("updated")
                backup.main()
                self.assertEqual((root / "backup" / source.name).read_text(), "updated")

    def test_backup_path_is_a_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "backup").write_text("keep")
            with patch("backup.Path.cwd", return_value=root):
                with self.assertRaisesRegex(NotADirectoryError, "Backup path"):
                    backup.main()
            self.assertEqual((root / "backup").read_text(), "keep")


if __name__ == "__main__":
    unittest.main()
