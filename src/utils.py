import json
import os
from typing import Any, Optional, List, Tuple

from pydantic import ValidationError

from src.models import FunctionDef, PromptTest


def read_json_file(file_path: str) -> Optional[Any]:
    if not os.path.exists(file_path):
        print(f"Error: File '{file_path}' not found.")
        return None

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data

    except json.JSONDecodeError as e:
        msg = f"Error: '{file_path}' is not valid JSON. Detail: {e}"
        print(msg)
        return None

    except Exception as e:
        msg = f"Unexpected error reading '{file_path}': {e}"
        print(msg)
        return None


def load_project_inputs(
    functions_path: str, tests_path: str
) -> Tuple[List[FunctionDef], List[PromptTest]]:

    print(f"Loading functions from: {functions_path}")
    raw_functions = read_json_file(functions_path)

    print(f"Loading tests from: {tests_path}")
    raw_tests = read_json_file(tests_path)

    valid_functions: List[FunctionDef] = []
    valid_tests: List[PromptTest] = []

    if raw_functions:
        try:
            valid_functions = [
                FunctionDef.model_validate(item) for item in raw_functions
            ]
        except ValidationError as e:
            print(f"Validation error in functions: {e}")

    if raw_tests:
        try:
            valid_tests = [
                PromptTest.model_validate(item) for item in raw_tests
            ]
        except ValidationError as e:
            print(f"Validation error in tests: {e}")

    return valid_functions, valid_tests
