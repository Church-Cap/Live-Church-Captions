"""Regression tests for the CI advisory decisions, using a temporary repository."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().with_name("review_audit.py")


class ReviewTests(unittest.TestCase):
    def check(self, packages, *, code="import qrcode", status=1, passes=False):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["git", "init", "-q"], cwd=tmp, check=True)
            Path(tmp, "sample.py").write_text(code)
            subprocess.run(["git", "add", "sample.py"], cwd=tmp, check=True)
            Path(tmp, "report.json").write_text(json.dumps({"dependencies": packages}))
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "report.json", str(status)], cwd=tmp,
                capture_output=True, text=True, env={**os.environ, "GITHUB_STEP_SUMMARY": ""},
            )
            self.assertEqual(result.returncode == 0, passes, result.stdout + result.stderr)

    def test_audit_must_complete(self):
        clean = [{"name": "example", "vulns": []}]
        self.check(clean, status=0, passes=True)
        self.check(clean, status=1)
        self.check(clean, status=2)
        self.check([], status=0)
        self.check([{"name": "example", "skip_reason": "unknown"}], status=0)

    def test_only_reviewed_versions_and_findings(self):
        pillow = {"name": "pillow", "version": "13.0.0", "vulns": [{"id": "CVE-2026-137940"}]}
        self.check([pillow], passes=True)
        self.check([pillow], code="from PIL import ImageMath")
        self.check([{**pillow, "version": "13.0.1"}])
        self.check([{**pillow, "vulns": pillow["vulns"] + [{"id": "new"}]}])

    def test_transformers_serving_requires_review(self):
        packages = [{"name": "transformers", "version": "4.57.6", "vulns": [{"id": "CVE-2026-145808"}]}]
        self.check(packages, code="from transformers import AutoTokenizer", passes=True)
        for code in ("transformers serve", '["transformers", "serve"]', "from transformers.commands import x"):
            with self.subTest(code=code):
                self.check(packages, code=code)


if __name__ == "__main__":
    unittest.main()
