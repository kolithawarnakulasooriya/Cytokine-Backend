import hashlib
import json

import yaml

from tests.helpers.contracts import MANIFEST, ROOT, SNAPSHOT


def test_bindings_cover_exact_operations_events_and_unchanged_hashes() -> None:
    bindings = json.loads(
        (ROOT / "specs/001-deliver-compatible-backend/contracts/bindings.json").read_text()
    )
    lock_path = ROOT / "contracts/upstream-lock.json"
    assert hashlib.sha256(lock_path.read_bytes()).hexdigest() == bindings["source_lock_sha256"]
    assert (
        hashlib.sha256((SNAPSHOT / "openapi.yaml").read_bytes()).hexdigest()
        == (bindings["openapi_sha256"])
    )
    api = yaml.safe_load((SNAPSHOT / "openapi.yaml").read_text())
    operations = {
        operation["operationId"]
        for path in api["paths"].values()
        for method, operation in path.items()
        if method in {"get", "post", "patch"}
    }
    assert len(operations) == 14
    assert operations == {item["operation_id"] for item in bindings["operations"]}
    assert len(bindings["events"]) == 6
    assert bindings["schema_case_count"] == len(MANIFEST["cases"]) == 194


def test_scenarios_are_complete_definitions_without_runtime_acceptance() -> None:
    baseline = json.loads((SNAPSHOT / "baseline.json").read_text())
    assert len(MANIFEST["scenarios"]) == 18
    assert {item["id"] for item in MANIFEST["scenarios"]} == set(baseline["required_scenarios"])
    for item in MANIFEST["scenarios"]:
        assert item["observed"] is False
        assert json.loads((SNAPSHOT / item["fixture"]).read_text())


def test_bodyless_logout_and_stream_string_are_explicit_cases() -> None:
    logout = [case for case in MANIFEST["cases"] if case["variant"] == "logout.response.204"]
    assert len(logout) == 2 and {case["absent_content"] for case in logout} == {True, False}
    assert all(case["schema_ref"] is None and "payload_file" not in case for case in logout)
    stream = [case for case in MANIFEST["cases"] if case["schema_ref"] == "literal:string"]
    assert len(stream) == 2 and all(
        case["variant"] == "streamRunEvents.response.200" for case in stream
    )
