from tests.helpers.environment import Clock, environment, unique_name


def test_environment_has_independent_keys_and_no_real_provider() -> None:
    first, second = environment(), environment()
    assert first["CYTOKINE_CSRF_SIGNING_KEY"] != second["CYTOKINE_CSRF_SIGNING_KEY"]
    assert first["CYTOKINE_CSRF_SIGNING_KEY"] != first["CYTOKINE_CURSOR_SIGNING_KEY"]
    assert not any("INFERENCE" in key for key in first)
    assert environment(CYTOKINE_ENV="development")["CYTOKINE_ENV"] == "development"
    assert first["CYTOKINE_ENV"] == "test"


def test_resource_names_and_clock_are_isolated() -> None:
    assert unique_name() != unique_name()
    assert unique_name().startswith("cytokine_test_")
    assert Clock()().utcoffset() is not None
