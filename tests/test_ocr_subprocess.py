from __future__ import annotations

import subprocess
import unittest
from unittest.mock import patch

from app.ocr import tesseract_engine


class TesseractSubprocessTests(unittest.TestCase):
    def test_processes_do_not_open_a_console_on_windows(self):
        completed = subprocess.CompletedProcess(["tesseract", "--version"], 0, stdout="Tesseract")
        with patch.object(tesseract_engine.subprocess, "run", return_value=completed) as run:
            self.assertTrue(tesseract_engine.TesseractEngine().is_available())

        expected_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        self.assertEqual(run.call_args.kwargs.get("creationflags", 0), expected_flags)
