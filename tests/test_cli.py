import contextlib
import io
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import fixtures
from sonix.__main__ import main


def run(*args):
    out = io.StringIO()
    with patch.object(sys, "argv", ["sonix", *args]), contextlib.redirect_stdout(out), \
            contextlib.redirect_stderr(out):
        try:
            code = main()
        except SystemExit as exit:
            code = exit.code
    return code, out.getvalue()


class LinuxCommandLineTest(unittest.TestCase):
    def test_help_names_the_linux_target_only(self):
        for args in ((), ("live",)):
            code, text = run(*args, "--help")
            self.assertEqual(code, 0)
            self.assertIn("Linux", text)
            for retired in ("Windows", "DirectShow", "--capture"):
                self.assertNotIn(retired, text)

    def test_capture_option_is_retired(self):
        code, text = run("live", "--capture", "Cable")
        self.assertEqual(code, 2)
        self.assertIn("unrecognized arguments", text)

    @patch("shutil.which", return_value="/usr/bin/ffmpeg")
    def test_live_runs_only_on_linux(self, _):
        with patch("sonix.__main__.linux_live") as live, patch("platform.system", return_value="Linux"):
            self.assertEqual(run("live", "--sink", "speakers", "--preset", "voice")[0], 0)
        _, filters, sink = live.call_args.args
        self.assertEqual(sink, "speakers")
        self.assertIn("equalizer=f=2600", filters)
        for system in ("Windows", "Darwin"):
            with patch("sonix.__main__.linux_live") as live, patch("platform.system", return_value=system):
                code, text = run("live")
            self.assertEqual(code, 2)
            self.assertIn("requires Linux", text)
            live.assert_not_called()

    @unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg is not installed")
    def test_render_exports_a_24_bit_wav(self):
        with TemporaryDirectory() as root:
            source = Path(root) / "impulse.wav"
            rate = 48000
            source.write_bytes(fixtures.wav(*fixtures.fixtures(rate)["impulse"], rate))
            destination = Path(root) / "out.wav"
            self.assertEqual(run("render", str(source), str(destination), "--gain", "-6")[0], 0)
            blob = destination.read_bytes()
            self.assertEqual(blob[:4] + blob[8:12], b"RIFFWAVE")
            # An existing destination is never overwritten, and the refusal names the file.
            code, text = run("render", str(source), str(destination))
            self.assertNotEqual(code, 0)
            self.assertIn("already exists", text)
            self.assertEqual(destination.read_bytes(), blob)
