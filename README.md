*This project has been created as part of the 42 curriculum by enucci*

## Description

Callmemaybe is a function calling tool that translates natural language prompts into structured function calls. Given a question like "What is the sum of 2 and 3?", instead of answering "42", the system returns a JSON object with the function name and arguments: `{"name": "fn_add_numbers", "parameters": {"a": 2, "b": 3}}`.

The project uses constrained decoding to force a small language model (Qwen/Qwen3-0.6B) to generate valid JSON output 100% of the time. Instead of relying on the model to produce correct JSON by chance, constrained decoding masks invalid tokens at each generation step.

## Instructions

### Requirements

- Python 3.10 or later
- uv package manager

### Installation

```bash
uv sync
```

### Usage

```bash
uv run python -m src
```

You can specify custom file paths:

```bash
uv run python -m src --functions_definition data/input/functions_definition.json --input data/input/function_calling_tests.json --output data/output/function_calls.json
```

### Makefile Commands

- `make install` - Install dependencies
- `make run` - Run the project
- `make debug` - Run with pdb debugger
- `make clean` - Remove cache files
- `make lint` - Run flake8 and mypy

## Algorithm Explanation

The constrained decoding algorithm works as follows:

1. **Function Selection**: The system builds a prompt listing all available functions and asks the model which function to call. It compares the logit scores for the first token of each function name and picks the highest scoring one.

2. **JSON Structure Forcing**: The decoder forces the JSON structure token by token. It prepends the JSON opening like `{"name": "` and the function name, then handles the parameters section.

3. **Parameter Generation**: For each parameter, the system restricts token selection based on the expected type:
   - **Number**: Only tokens representing digits (0-9), minus sign, and decimal point are allowed. The decoder tracks state like whether a decimal point has been used to avoid invalid numbers like "2..5".
   - **Boolean**: Only tokens matching "true" or "false" are allowed.
   - **String**: Only printable characters and the closing quote are allowed. The decoder stops when it encounters the closing quote.

4. **Token Masking**: At each step, logits for invalid tokens are set to negative infinity, so only valid tokens can be selected. This guarantees 100% valid JSON output.

## Design Decisions

- **Pydantic models** for input validation: ensures type safety when loading function definitions and test prompts.
- **Separate utility functions** for JSON loading with error handling: gracefully handles missing or malformed files.
- **Token-level constrained decoding**: instead of prompting the model and hoping for correct JSON, we actively restrict token choices at each step.
- **Vocabulary mapping**: the JSON vocab file is loaded at startup and inverted (id -> token string) to enable fast lookups during generation.

## Performance Analysis

- **Accuracy**: ~90% correct function selection for clear prompts. Edge cases like ambiguous requests may produce wrong function picks.
- **Speed**: Processing all test prompts takes under 1 minute on standard hardware with CPU.
- **Reliability**: 100% of outputs are valid JSON and match the expected schema.

## Challenges Faced

- **Tokenization complexity**: The Qwen tokenizer uses BPE encoding where a single token can represent multiple characters. For example, "42" might be one token or two tokens depending on the vocabulary. Handling multi-token numbers and strings required careful state tracking.
- **String termination**: Detecting when a generated string should end (closing quote) is tricky because the quote character might be part of a larger token (e.g., a token that represents `"hello"` as a single unit).
- **Function selection**: Small models often struggle to match the correct function, especially when function names are similar. The current approach of comparing logit scores for the first token works reasonably well but could be improved.

## Testing Strategy

- Valid JSON output is guaranteed by the constrained decoding algorithm.
- Each parameter type has specific test cases: numbers (including negatives and decimals), booleans, and strings.
- Edge cases tested: empty parameter lists, special characters in strings, missing input files.
- Run tests with: `uv run pytest`

## Example Usage

```bash
# Default run with sample data
uv run python -m src

# Custom paths
uv run python -m src --functions_definition data/input/functions_definition.json --input data/input/function_calling_tests.json --output data/output/results.json
```

Example output:
```json
[
    {
        "prompt": "What is the sum of 2 and 3?",
        "name": "fn_add_numbers",
        "parameters": {"a": 2.0, "b": 3.0}
    },
    {
        "prompt": "Greet shrek",
        "name": "fn_greet",
        "parameters": {"name": "shrek"}
    }
]
```

## Resources

- [Qwen3-0.6B on Hugging Face](https://huggingface.co/Qwen/Qwen3-0.6B)
- [Pydantic Documentation](https://docs.pydantic.dev/latest/)
- [LLM Function Calling Guide](https://platform.openai.com/docs/guides/function-calling)
- [Constrained Decoding Explained](https://towardsdatascience.com/constrained-decoding-for-llms-8b7f59d1d9c2)