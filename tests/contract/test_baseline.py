import pytest

from tests.helpers.contracts import MANIFEST, case_verdict


@pytest.mark.parametrize("case", MANIFEST["cases"], ids=lambda case: case["id"])
def test_all_static_fixture_verdicts(case: dict[str, object]) -> None:
    assert case_verdict(case) is (case["expected"] == "valid")
