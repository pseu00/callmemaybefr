import json
import tempfile
from pathlib import Path

from src.utils import read_json_file, load_project_inputs
from src.models import FunctionDef, PromptTest


def test_read_json_file_valid() -> None:
    data = {"key": "value"}
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", delete=False
    ) as f:
        json.dump(data, f)
        fpath = f.name

    result = read_json_file(fpath)
    assert result == data
    Path(fpath).unlink()


def test_read_json_file_missing() -> None:
    result = read_json_file("/nonexistent/file.json")
    assert result is None


def test_read_json_file_invalid() -> None:
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", delete=False
    ) as f:
        f.write("not valid json")
        fpath = f.name

    result = read_json_file(fpath)
    assert result is None
    Path(fpath).unlink()


def test_load_project_inputs_valid() -> None:
    functions_data = [
        {
            "name": "fn_test",
            "description": "Test function",
            "parameters": {"x": {"type": "number"}},
            "returns": {"type": "number"},
        }
    ]
    tests_data = [{"prompt": "test prompt"}]

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", delete=False
    ) as f:
        json.dump(functions_data, f)
        fpath_func = f.name

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", delete=False
    ) as f:
        json.dump(tests_data, f)
        fpath_tests = f.name

    functions, tests = load_project_inputs(fpath_func, fpath_tests)

    assert len(functions) == 1
    assert isinstance(functions[0], FunctionDef)
    assert functions[0].name == "fn_test"

    assert len(tests) == 1
    assert isinstance(tests[0], PromptTest)
    assert tests[0].prompt == "test prompt"

    Path(fpath_func).unlink()
    Path(fpath_tests).unlink()


def test_load_project_inputs_missing_files() -> None:
    functions, tests = load_project_inputs(
        "/nonexistent/functions.json", "/nonexistent/tests.json"
    )
    assert functions == []
    assert tests == []