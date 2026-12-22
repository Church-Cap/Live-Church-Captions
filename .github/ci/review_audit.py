"""Check pip-audit JSON against the December 2026 reachability review."""

import json
import os
from pathlib import Path
import subprocess
import sys


# Match only the exact audited combinations. A new finding or a package
# change needs a fresh review. See docs/project/V0.9.0_DEPENDENCY_AUDIT.md.
REVIEWED = {
    ("pillow", "13.0.0", "CVE-2026-137940"): (
        "ImageMath",
        r"imagemath",
    ),
    ("transformers", "4.57.6", "CVE-2026-145808"): (
        "Transformers server",
        r"transformers[.](cli|commands)|from[[:space:]]+transformers[[:space:]]+import.*(cli|commands)"
        r"|transformers(-cli)?[^[:alnum:]_]+(serve|chat)([^[:alnum:]_]|$)|ServeCommand|/load_model|/v1/audio/transcriptions",
    ),
}


def review(report, status):
    dependencies = report["dependencies"]
    if not dependencies or status not in (0, 1):
        raise SystemExit("The dependency audit did not complete.")
    findings = []
    for package in dependencies:
        if "skip_reason" in package:
            raise SystemExit(f"Could not audit {package['name']}")
        for vuln in package["vulns"]:
            findings.append((package["name"].lower(), package["version"], vuln["id"]))
    if bool(findings) != bool(status):
        raise SystemExit("Audit status and reported findings disagree.")
    failed = False
    for key in findings:
        label = " ".join(key)
        if key not in REVIEWED:
            print(f"Unreviewed advisory: {label}")
            failed = True
            continue
        feature, pattern = REVIEWED[key]
        # git grep exits 1 only for a successful search with no matches.
        result = subprocess.run([
            "git", "grep", "-ilE", pattern, "--", "*.py", "*.rs", "*.js", "*.ts",
            "*.sh", "*.cmd", "*.ps1", "*.spec", "*.toml", "*.yml", "*.yaml", "docker/*",
            ":(exclude).github/ci/*",
        ])
        if result.returncode != 1:
            print(f"Review {label} again. Could not rule out use of {feature}.")
            failed = True
            continue
        note = f"{label} — reviewed, no direct use of {feature} detected"
        print(note)
        if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
            with open(summary, "a", encoding="utf-8") as stream:
                print(f"- {note}", file=stream)
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    review(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), int(sys.argv[2]))
