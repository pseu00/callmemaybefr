from src.models import FunctionDef, PromptTest, ParameterDef, ReturnDef


def test_function_def_valid() -> None:
    func = FunctionDef(
        name="fn_test",
        description="test",
        parameters={"x": ParameterDef(type="number")},
        returns=ReturnDef(type="number"),
    )
    assert func.name == "fn_test"
    assert func.parameters["x"].type == "number"


def test_function_def_no_params() -> None:
    func = FunctionDef(
        name="fn_empty",
        description="no params",
        parameters={},
        returns=ReturnDef(type="string"),
    )
    assert func.name == "fn_empty"
    assert func.parameters == {}


def test_prompt_test_valid() -> None:
    test = PromptTest(prompt="What is 2+2?")
    assert test.prompt == "What is 2+2?"