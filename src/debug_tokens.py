"""Debug script to check how function names are tokenized."""
from llm_sdk import Small_LLM_Model

model = Small_LLM_Model()
names = [
    "fn_add_numbers", "fn_greet", "fn_reverse_string",
    "fn_is_even", "fn_make_pizza",
    "fn_multiply_three_numbers", "fn_get_current_time"
]

for name in names:
    tokens = model.encode(name).tolist()[0]
    token_strs = [model.decode([t]) for t in tokens]
    print(f"{name:30s} -> tokens: {tokens} -> strings: {token_strs}")
