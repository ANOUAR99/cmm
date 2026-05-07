import math
from typing import List
from src.llm_manager import LLMManager
from src.schemas import FunctionDefinition


class ConstrainedDecoder:
    def __init__(
        self,
        llm_manager: LLMManager,
        function_list: List[FunctionDefinition],
    ):
        self.llm_manager = llm_manager
        self.funclist = function_list

    def generate(self, prompt: str) -> str:
        input_id = self.llm_manager.model.encode(prompt)

        list_id = input_id[0].tolist()
        generated_text = ""

        for _ in range(30):
            logits = self.llm_manager.model.get_logits_from_input_ids(list_id)
            logits = self._filter_logits(logits, generated_text)

            best_token_id = logits.index(max(logits))
            best_token_text = self.llm_manager.vocab[best_token_id]

            generated_text += best_token_text
            list_id.append(best_token_id)

            if "}" in generated_text:
                break

        return generated_text.replace("Ġ", " ")

    def _filter_logits(
        self, logits: list[float], generated_text: str
    ) -> list[float]:
        target = '{"name": "'

        if len(generated_text) < len(target):
            next_char = target[len(generated_text)]
            var_inp = self.llm_manager.model.encode(next_char)
            var_id = var_inp[0].tolist()[0]

            logits = [-math.inf] * len(logits)
            logits[var_id] = 0.0

        else:
            current_name = generated_text[len(target):]
            allowed_chars = []

            for func in self.funclist:
                if current_name == func.name:
                    allowed_chars.append('"')
                elif current_name == func.name + '"':
                    allowed_chars.append('}')
                elif func.name.startswith(current_name):
                    if len(current_name) < len(func.name):
                        next_letter = func.name[len(current_name)]
                        allowed_chars.append(next_letter)

            logits = [-math.inf] * len(logits)
            for char in allowed_chars:
                char_inp = self.llm_manager.model.encode(char)
                char_id = char_inp[0].tolist()[0]
                logits[char_id] = 0.0

        return logits
