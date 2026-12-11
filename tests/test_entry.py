"""Tests for the Restart Required one-liner entry.

Mirrors the bounty gate (house template judged-artifact):
/output/entry.txt must be UTF-8 text of 1 to 199 characters, not only
white space. Runs main.py in a temp output dir and checks the bytes.
"""

import os
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN = os.path.join(REPO, "main.py")
LINE = (
    "Restart Required to Install Updates: your agent was 12,000 "
    "tokens into the report. It will now forget the report, the "
    "tabs, and you."
)


class TestEntry(unittest.TestCase):
    def test_line_shape(self):
        self.assertEqual(len(LINE), 132)
        self.assertTrue(1 <= len(LINE) <= 199)
        self.assertEqual(LINE, LINE.strip())
        self.assertNotIn("\n", LINE)
        self.assertTrue(LINE.startswith("Restart Required"))
        LINE.encode("utf-8")

    def test_main_writes_entry_txt(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, MAKEFUN_OUTPUT_DIR=tmp)
            res = subprocess.run(
                [sys.executable, MAIN],
                env=env,
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            path = os.path.join(tmp, "entry.txt")
            with open(path, "rb") as f:
                raw = f.read()
            self.assertEqual(raw.decode("utf-8"), LINE)
            # make.fun reads outputs as another user: 0644, no newline.
            self.assertEqual(oct(os.stat(path).st_mode & 0o777), "0o644")
            self.assertFalse(raw.endswith(b"\n"))

    def test_deterministic(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, MAKEFUN_OUTPUT_DIR=tmp)
            outs = []
            for _ in range(2):
                subprocess.run(
                    [sys.executable, MAIN],
                    env=env,
                    capture_output=True,
                    timeout=30,
                    check=True,
                )
                with open(os.path.join(tmp, "entry.txt"), "rb") as f:
                    outs.append(f.read())
            self.assertEqual(outs[0], outs[1])


if __name__ == "__main__":
    unittest.main()
