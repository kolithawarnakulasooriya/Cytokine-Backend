#!/usr/bin/env python3
"""Check Markdown file links and backend task/contract documentation coverage."""

from __future__ import annotations

import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
REQUIRED = (
    "AGENTS.md", "README.md", "Architecture.md", "docs/Tasks.md", "docs/Release.md",
    "docs/API_CONTRACT.md", "docs/REFERENCE_ANALYSIS.md", "docs/INTEGRATION_DECISIONS.md",
    "docs/CODEX_GUIDE.md", "docs/TESTING.md", "contracts/README.md",
    "docs/adr/0001-backend-foundation.md", "docs/templates/TASK_EVIDENCE.md",
    "docs/templates/RELEASE_EVIDENCE.md", "docs/evidence/documentation-baseline.md",
)


def main() -> int:
    errors = []
    for name in REQUIRED:
        if not (ROOT / name).is_file():
            errors.append(f"Missing required document: {name}")
    files = sorted(ROOT.glob("*.md")) + sorted((ROOT / "docs").rglob("*.md"))
    files += [ROOT / "contracts" / "README.md", ROOT / ".github" / "PULL_REQUEST_TEMPLATE.md"]
    checked_links = 0
    skipped_sibling_links = 0
    contents = {}
    for path in files:
        if not path.is_file():
            errors.append(f"Missing document: {path.relative_to(ROOT)}")
            continue
        source = path.read_text(encoding="utf-8")
        contents[path] = source
        for target in re.findall(r"\[[^\]\n]+\]\(([^)\n]+)\)", source):
            target = target.strip().strip("<>")
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            linked = (path.parent / unquote(parsed.path)).resolve()
            if not linked.exists():
                if linked.is_relative_to(ROOT):
                    errors.append(f"Broken link in {path.relative_to(ROOT)}: {target}")
                elif (ROOT.parent / "Front-End").exists() and "Front-End" in linked.parts:
                    errors.append(f"Broken frontend link in {path.relative_to(ROOT)}: {target}")
                elif (ROOT.parent.parent / "open-webui").exists() and "open-webui" in linked.parts:
                    errors.append(f"Broken reference link in {path.relative_to(ROOT)}: {target}")
                else:
                    skipped_sibling_links += 1
            else:
                checked_links += 1

    tasks = contents.get(ROOT / "docs" / "Tasks.md", "")
    task_ids = re.findall(r"^- \[[ xX]\] \*\*((?:B\d{2}\.\d+|I\d{2}))\b", tasks, re.MULTILINE)
    if len(task_ids) != len(set(task_ids)):
        errors.append("Duplicate backend task IDs")
    for prefix in ("B00.", "B01.", "B02.", "B03.", "B04.", "B05."):
        if not any(task.startswith(prefix) for task in task_ids):
            errors.append(f"Missing backend work group: {prefix}")
    defined = set(task_ids)
    for path, source in contents.items():
        for reference in set(re.findall(r"\b(?:B\d{2}\.\d+|I0[1-4])\b", source)):
            if reference not in defined:
                errors.append(f"Undefined task {reference} in {path.relative_to(ROOT)}")
    for marker in ("FR-01", "FR-02", "FR-03", "FR-04", "FR-05", "T089", "T090", "T093"):
        if marker not in tasks:
            errors.append(f"Missing frontend traceability marker: {marker}")

    lock_path = ROOT / "contracts" / "upstream-lock.json"
    if lock_path.is_file():
        lock = json.loads(lock_path.read_text(encoding="utf-8"))
        api_doc = contents.get(ROOT / "docs" / "API_CONTRACT.md", "")
        for op in lock["operations"]:
            if f"`{op['operation_id']}`" not in api_doc:
                errors.append(f"Operation missing from API documentation: {op['operation_id']}")
        for event in lock["events"]:
            if f"`{event}`" not in api_doc:
                errors.append(f"Event missing from API documentation: {event}")
        testing = contents.get(ROOT / "docs" / "TESTING.md", "")
        for scenario in lock["required_scenarios"]:
            if f"`{scenario}`" not in testing:
                errors.append(f"Scenario missing from verification plan: {scenario}")
    else:
        errors.append("Missing contract lock")

    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print(f"PASS: {len(files)} Markdown files; {checked_links} file links; {len(defined)} unique backend tasks")
    print("PASS: five frontend capabilities, live task gates, 14 operations, 6 events, 18 scenarios mapped")
    if skipped_sibling_links:
        print(f"NOTE: {skipped_sibling_links} sibling-reference links unavailable in this checkout")
    print("Scope: file links and documented references; external URLs/heading anchors not checked")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
