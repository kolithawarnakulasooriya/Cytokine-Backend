#!/usr/bin/env python3
"""Check pinned contract bytes and references; this is not schema conformance."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "contracts" / "frontend"


def inventory(directory: Path) -> dict[str, str]:
    if not directory.is_dir():
        raise ValueError(f"Missing contract directory: {directory}")
    result = {}
    for path in sorted(directory.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"Contract snapshot cannot contain symlinks: {path}")
        if path.is_file():
            result[path.relative_to(directory).as_posix()] = hashlib.sha256(
                path.read_bytes()
            ).hexdigest()
    return result


def compare(actual: dict[str, str], expected: dict[str, str], label: str) -> None:
    missing = sorted(expected.keys() - actual.keys())
    extra = sorted(actual.keys() - expected.keys())
    changed = sorted(k for k in actual.keys() & expected.keys() if actual[k] != expected[k])
    if missing or extra or changed:
        raise ValueError(
            f"{label} differs: missing={missing}, extra={extra}, changed={changed}"
        )


def load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def resolve_reference(origin: Path, reference: str) -> object:
    parsed = urlsplit(reference)
    if parsed.scheme or parsed.netloc or parsed.query:
        raise ValueError(f"Nonlocal schema reference is not permitted: {reference}")
    target = (origin.parent / unquote(parsed.path)).resolve() if parsed.path else origin
    if not target.is_relative_to(SNAPSHOT.resolve()) or not target.is_file():
        raise ValueError(f"Missing/outside schema reference from {origin.name}: {reference}")
    document = load_json(target)
    pointer = unquote(parsed.fragment)
    if pointer:
        if not pointer.startswith("/"):
            raise ValueError(f"Unsupported schema anchor: {reference}")
        for token in pointer[1:].split("/"):
            token = token.replace("~1", "/").replace("~0", "~")
            document = document[int(token)] if isinstance(document, list) else document[token]
    return document


def inspect_references(value: object, origin: Path) -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            if key == "$ref":
                resolve_reference(origin, child)
            else:
                inspect_references(child, origin)
    elif isinstance(value, list):
        for child in value:
            inspect_references(child, origin)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Optionally compare a frontend contracts directory")
    args = parser.parse_args()
    try:
        lock = load_json(ROOT / "contracts" / "upstream-lock.json")
        expected = lock["sha256"]
        compare(inventory(SNAPSHOT), expected, "Backend snapshot")
        if len(expected) != lock["file_count"]:
            raise ValueError("Lock file_count does not match hash inventory")
        if args.source:
            compare(inventory(args.source.resolve()), expected, "Frontend source")

        baseline = load_json(SNAPSHOT / "baseline.json")
        manifest = load_json(SNAPSHOT / "examples" / "manifest.json")
        version = lock["contract_version"]
        if baseline["version"] != version or manifest["baseline_version"] != version:
            raise ValueError("Baseline, manifest, and lock versions differ")
        if baseline["required_scenarios"] != lock["required_scenarios"]:
            raise ValueError("Required scenarios differ from lock")

        for name in expected:
            if name.endswith(".json"):
                document = load_json(SNAPSHOT / name)
                if name.startswith("schemas/"):
                    inspect_references(document, SNAPSHOT / name)

        openapi = (SNAPSHOT / "openapi.yaml").read_text(encoding="utf-8")
        # The pinned OpenAPI uses YAML flow mappings; parse its operation IDs only.
        # Full YAML/OpenAPI semantics are deliberately left to B00.3 conformance.
        operation_ids = re.findall(r"['\"]?operationId['\"]?\s*:\s*['\"]([^'\"]+)", openapi)
        expected_ids = [op["operation_id"] for op in lock["operations"]]
        if sorted(operation_ids) != sorted(expected_ids) or len(set(operation_ids)) != 14:
            raise ValueError("OpenAPI operation ID inventory differs from the 14-route lock")
        events_schema = load_json(SNAPSHOT / "schemas" / "events.schema.json")
        event_types = sorted(
            definition["properties"]["type"]["const"]
            for definition in events_schema["$defs"].values()
            if "properties" in definition and "type" in definition["properties"]
        )
        if event_types != sorted(lock["events"]) or len(event_types) != 6:
            raise ValueError("Event inventory differs from the six-event lock")

        case_ids = set()
        for case in manifest["cases"]:
            if case["id"] in case_ids or case["baseline_version"] != version:
                raise ValueError(f"Duplicate or wrong-version case: {case['id']}")
            case_ids.add(case["id"])
            if "payload_file" in case:
                payload = SNAPSHOT / case["payload_file"]
                if payload.relative_to(SNAPSHOT).as_posix() not in expected:
                    raise ValueError(f"Unpinned case payload: {case['id']}")
                load_json(payload)
            elif case.get("variant") != "logout.response.204" or not isinstance(
                case.get("absent_content"), bool
            ):
                raise ValueError(f"Case has neither payload nor 204 content metadata: {case['id']}")
            if case["kind"] == "schema":
                if case["schema_ref"] == "literal:string":
                    if case.get("variant") != "streamRunEvents.response.200":
                        raise ValueError(f"Unexpected literal schema: {case['id']}")
                elif case["schema_ref"] is not None:
                    resolve_reference(SNAPSHOT / "schemas" / "manifest-anchor.json", case["schema_ref"])
                elif case.get("variant") != "logout.response.204":
                    raise ValueError(f"Missing schema reference: {case['id']}")
                if case["expected"] not in {"valid", "invalid"}:
                    raise ValueError(f"Unknown expected schema verdict: {case['id']}")
        for scenario in manifest["scenarios"]:
            fixture = scenario["fixture"]
            if fixture not in expected:
                raise ValueError(f"Unpinned scenario fixture: {scenario['id']}")
            load_json(SNAPSHOT / fixture)
        scenario_ids = [scenario["id"] for scenario in manifest["scenarios"]]
        if sorted(scenario_ids) != sorted(lock["required_scenarios"]):
            raise ValueError("Manifest scenario inventory differs from required scenarios")
        if len(case_ids) != 194 or len(scenario_ids) != 18:
            raise ValueError("Fixture counts changed; review and update the baseline expectations")

        print(
            f"PASS: {len(expected)} pinned files; 14 operations; 6 events; "
            f"194 case references; 18 scenarios; {version}"
        )
        if args.source:
            print("PASS: frontend source matches every pinned contract byte")
        print("Scope: integrity/inventory only; no schema verdict or live behavior claim")
        return 0
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
