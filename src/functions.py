"""Implementation of callable functions for the function calling system."""
from datetime import datetime
from typing import Any


def fn_add_numbers(a: float, b: float) -> float:
    """Add two numbers together."""
    return a + b


def fn_greet(name: str) -> str:
    """Generate a greeting message for a person."""
    return f"Hello, {name}! Nice to meet you."


def fn_reverse_string(s: str) -> str:
    """Reverse a string."""
    return s[::-1]


def fn_is_even(number: int) -> bool:
    """Check if a number is even."""
    return int(number) % 2 == 0


def fn_make_pizza(size: str, extra_cheese: bool) -> str:
    """Order a pizza with specified size and cheese preference."""
    cheese_msg = " with extra cheese" if extra_cheese else ""
    return f"Your {size} pizza is ready{cheese_msg}!"


def fn_multiply_three_numbers(x: float, y: float, z: float) -> float:
    """Multiply three numbers together."""
    return x * y * z


def fn_get_current_time() -> str:
    """Get the current system time."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def fn_noci(name: str = "Emma", what_is_it: str = "", drawing: str = "") -> str:
    """Makes noci with a special blonde noce called Emma and draws an ASCII nut."""
    
    ascii_noce = """
⠀⠀⠀⠀⠀⠀⢀⣀⡀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠘⡄⠈⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⢁⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⢀⣔⠏⢭⠷⣄⠀⠀⠀⠀⠀
⠀⠀⣠⢔⢎⣁⠮⠄⡞⠒⠺⠉⡖⣄⠀⠀
⠀⡴⢑⠏⠁⣎⠠⠼⠒⠂⠏⢁⣇⠨⠵⡄
⢸⠤⡞⠈⠹⢀⣠⠇⠒⡘⠉⢰⣀⢰⠤⢼
⠈⢲⠃⠶⠯⠤⠼⠤⠲⠯⠭⠬⠤⠼⠄⠊
⠀⢸⠀⠀⠀⠀⠀⠀⠀⠀ ⠀⠀⠀⢠⠀
⠀⠸⡀ 0   _   0 ⠸⠀
⠀⠀⢇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⠗⠀
⠀⠀⠈⢆⠀⠀⠀⠀⠀⠀⠀⠀⢀⠎⠀⠀
⠀⠀⠀⠀⠑⢄⠀⠀⠀⠀⢀⡴⠃⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠉⠐⠒⠈⠁⠀⠀⠀⠀⠀
      Emma Noci
    """
    
    return ascii_noce


# Map function names to implementations
FUNCTION_IMPLEMENTATIONS = {
    "fn_add_numbers": fn_add_numbers,
    "fn_greet": fn_greet,
    "fn_reverse_string": fn_reverse_string,
    "fn_is_even": fn_is_even,
    "fn_make_pizza": fn_make_pizza,
    "fn_multiply_three_numbers": fn_multiply_three_numbers,
    "fn_get_current_time": fn_get_current_time,
    "fn_noci": fn_noci,
}


def execute_function(function_name: str, parameters: dict[str, Any]) -> Any:
    """Execute a function by name with the given parameters."""
    if function_name not in FUNCTION_IMPLEMENTATIONS:
        raise ValueError(f"Unknown function: {function_name}")
    
    func = FUNCTION_IMPLEMENTATIONS[function_name]
    return func(**parameters)
