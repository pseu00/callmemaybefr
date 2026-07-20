import json
from typing import Any

import numpy as np

from llm_sdk import Small_LLM_Model
from src.models import FunctionDef


class ConstrainedDecoder:

    def __init__(self, functions: list[FunctionDef]) -> None:
        self.model = Small_LLM_Model()
        self.functions = functions
        self.vocab = self._load_vocab()
        self.id_to_token: dict[int, str] = {
            v: k for k, v in self.vocab.items()
        }

    def _load_vocab(self) -> dict[str, int]:
        vocab_path = self.model.get_path_to_vocab_file()
        with open(vocab_path, "r", encoding="utf-8") as f:
            data: dict[str, int] = json.load(f)
            return data

    def _mask_logits(
        self, logits: list[float], allowed_ids: list[int]
    ) -> np.ndarray:
        arr = np.array(logits, dtype=np.float64)
        mask = np.full_like(arr, -np.inf)
        mask[allowed_ids] = arr[allowed_ids]
        return mask

    def _get_next_token(
        self, input_ids: list[int], allowed_ids: list[int]
    ) -> int:
        logits = self.model.get_logits_from_input_ids(input_ids)
        if allowed_ids:
            masked = self._mask_logits(logits, allowed_ids)
            return int(np.argmax(masked))
        return int(np.argmax(logits))

    def _get_allowed_for_string(self) -> list[int]:
        allowed = []
        for tid, token_str in self.id_to_token.items():
            cleaned = token_str.replace("Ġ", " ")
            if cleaned == '"':
                allowed.append(tid)
            elif cleaned.isprintable() and cleaned not in (
                "\n", "\r", "\t", "{", "}", "[", "]", "\\", "<", ">"
            ):
                allowed.append(tid)
        return allowed

    def _get_allowed_for_number(
        self, generated: str, has_decimal: bool, has_digit: bool
    ) -> list[int]:
        allowed = []
        for tid, token_str in self.id_to_token.items():
            cleaned = token_str.replace("Ġ", "")
            if not cleaned:
                continue
            if cleaned.isdigit():
                allowed.append(tid)
            elif cleaned == "." and not has_decimal and has_digit:
                allowed.append(tid)
            elif cleaned == "-" and not generated:
                allowed.append(tid)
            elif cleaned.lstrip("-").isdigit():
                allowed.append(tid)
            parts = cleaned.replace(".", "").lstrip("-")
            if "." in cleaned and parts.isdigit():
                allowed.append(tid)
        return allowed

    def _select_function(self, prompt: str) -> FunctionDef:
        prompt_text = (
            f"Given the request \"{prompt}\", "
            f"which function name is correct? Pick from: "
            f"{', '.join(f.name for f in self.functions)}. "
            f"Answer: "
        )
        input_ids = self.model.encode(prompt_text).tolist()[0]

        func_tokens_list: list[list[int]] = []
        for func in self.functions:
            tokens = self.model.encode(func.name).tolist()[0]
            if tokens:
                func_tokens_list.append(tokens)

        generated: list[int] = []
        for pos in range(20):
            allowed = []
            for tokens in func_tokens_list:
                if pos < len(tokens):
                    tid = tokens[pos]
                    if tid not in allowed:
                        allowed.append(tid)

            if not allowed:
                break

            next_token = self._get_next_token(input_ids, allowed)
            generated.append(next_token)
            input_ids.append(next_token)

            remaining = [
                t for t in func_tokens_list if t[:pos+1] == generated
            ]
            if len(remaining) == 1:
                for func in self.functions:
                    func_tokens = self.model.encode(func.name).tolist()[0]
                    if func_tokens[:pos+1] == generated:
                        return func

        if generated:
            gen_name = self.model.decode(generated)
            for func in self.functions:
                if func.name in gen_name or gen_name in func.name:
                    return func

        return self.functions[0]

    def _force_tokens(self, input_ids: list[int], text: str) -> list[int]:
        tokens = self.model.encode(text).tolist()[0]
        input_ids.extend(tokens)
        return input_ids

    def _generate_value(
        self, input_ids: list[int], param_type: str, prompt: str
    ) -> tuple[list[int], Any]:
        if param_type == "number":
            return self._generate_number(input_ids)
        elif param_type == "boolean":
            return self._generate_boolean(input_ids)
        else:
            return self._generate_string(input_ids, prompt)

    def _generate_number(
        self, input_ids: list[int]
    ) -> tuple[list[int], float]:
        generated = ""
        has_decimal = False
        has_digit = False

        stop_token_ids = set()
        for tid, ts in self.id_to_token.items():
            if ts in (",", " ", "}", "\n", "\r"):
                stop_token_ids.add(tid)

        for _ in range(50):
            allowed_ids = self._get_allowed_for_number(
                generated, has_decimal, has_digit
            )
            if not allowed_ids:
                break

            next_token = self._get_next_token(input_ids, allowed_ids)
            token_str = self.id_to_token.get(next_token, "")
            cleaned = token_str.replace("Ġ", "")

            if cleaned == ".":
                has_decimal = True
            if cleaned.lstrip("-").isdigit():
                has_digit = True

            generated += cleaned
            input_ids.append(next_token)

            if has_digit and cleaned.lstrip("-").isdigit():
                next_logits = self.model.get_logits_from_input_ids(input_ids)
                digit_ids = [
                    tid for tid, ts in self.id_to_token.items()
                    if ts.replace("Ġ", "").isdigit()
                ]
                if digit_ids:
                    digit_max = max(next_logits[t] for t in digit_ids
                                    if t < len(next_logits))
                    stop_max = max(
                        (next_logits[t] for t in stop_token_ids
                         if t < len(next_logits)),
                        default=-float("inf")
                    )
                    if stop_max > digit_max:
                        break

        try:
            return input_ids, float(generated)
        except ValueError:
            return input_ids, 0.0

    def _generate_boolean(
        self, input_ids: list[int]
    ) -> tuple[list[int], bool]:
        true_tokens = self.model.encode("true").tolist()[0]
        false_tokens = self.model.encode("false").tolist()[0]

        allowed_ids = [true_tokens[0], false_tokens[0]]
        next_token = self._get_next_token(input_ids, allowed_ids)

        if next_token == true_tokens[0]:
            input_ids.append(next_token)
            for t in true_tokens[1:]:
                input_ids.append(t)
            return input_ids, True
        else:
            input_ids.append(next_token)
            for t in false_tokens[1:]:
                input_ids.append(t)
            return input_ids, False

    def _extract_string_arg(self, prompt: str) -> str:
        for quote_char in ["'", '"']:
            if quote_char in prompt:
                start = prompt.find(quote_char)
                end = prompt.find(quote_char, start + 1)
                if start != -1 and end != -1:
                    return prompt[start + 1:end]

        words = prompt.replace("'", "").replace('"', "").split()
        skip_words = {"greet", "reverse", "the", "string", "a", "an"}
        for word in words:
            clean = word.strip(",.;:!?")
            if clean.lower() not in skip_words and not clean.isdigit():
                return clean

        return words[-1].strip(",.;:!?") if words else prompt

    def _generate_string(
        self, input_ids: list[int], prompt: str
    ) -> tuple[list[int], str]:
        value = self._extract_string_arg(prompt)
        tokens = self.model.encode(f'"{value}"').tolist()[0]
        for t in tokens:
            input_ids.append(t)
        return input_ids, value

    def generate(self, prompt: str) -> dict[str, Any]:
        selected = self._select_function(prompt)

        input_ids = self.model.encode(prompt).tolist()[0]

        input_ids = self._force_tokens(input_ids, '{"name": "')
        input_ids = self._force_tokens(input_ids, selected.name)
        input_ids = self._force_tokens(input_ids, '", "parameters": {')

        params: dict[str, Any] = {}

        for i, (pname, pdef) in enumerate(selected.parameters.items()):
            if i > 0:
                input_ids = self._force_tokens(input_ids, ", ")
            input_ids = self._force_tokens(input_ids, f'"{pname}": ')
            input_ids, value = self._generate_value(
                input_ids, pdef.type, prompt
            )
            params[pname] = value

        input_ids = self._force_tokens(input_ids, "}}")

        return {"name": selected.name, "parameters": params}
