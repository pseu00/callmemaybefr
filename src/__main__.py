import argparse
import json
import sys
from pathlib import Path

from src.cod_prova import ConstrainedDecoder
from src.utils import load_project_inputs


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Function calling system for LLMs."
    )
    parser.add_argument(
        "--functions_definition",
        type=str,
        default="data/input/functions_definition.json",
        help="Path to functions definition JSON file.",
    )
    parser.add_argument(
        "--input",
        type=str,
        default="data/input/function_calling_tests.json",
        help="Path to input test prompts JSON file.",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="data/output/function_calling_results.json",
        help="Path to output results JSON file.",
    )
    return parser.parse_args()


def write_output(output_path: str, results: list[dict]) -> None:
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    with open(out, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print(f"Output written to: {out.resolve()}")


def main() -> None:
    args = parse_args()

    print("Loading input files...")
    functions, tests = load_project_inputs(
        args.functions_definition, args.input
    )

    if not functions or not tests:
        print("Error: Could not load required input files.")
        sys.exit(1)

    print(f"Loaded {len(functions)} functions and {len(tests)} test prompts.")

    print("Initializing constrained decoder (this may take a moment)...")
    decoder = ConstrainedDecoder(functions)

    results: list[dict] = []
    for i, test in enumerate(tests):
        print(f"\nProcessing prompt {i + 1}/{len(tests)}: {test.prompt!r}")
        try:
            result = decoder.generate(test.prompt)
            output_entry = {
                "prompt": test.prompt,
                "name": result["name"],
                "parameters": result["parameters"],
            }
            print(f"  -> {result['name']}({result['parameters']})")
            results.append(output_entry)
        except Exception as e:
            print(f"  -> Error: {e}")
            results.append({
                "prompt": test.prompt,
                "name": "",
                "parameters": {},
            })

    write_output(args.output, results)
    print(f"\nDone! Processed {len(results)} prompts successfully.")


if __name__ == "__main__":
    main()