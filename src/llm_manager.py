import json
import sys
from typing import Dict
from llm_sdk import Small_LLM_Model


class LLMManager:
    def __init__(self):
        print("Initializing LLM Model...")
        self.model = Small_LLM_Model()
        self.vocab = self._load_vocabulary()
        print(len(self.vocab))

    def _load_vocabulary(self) -> Dict[int, str]:
        vocab_path = self.model.get_path_to_vocab_file()
        parsed_vocab = {}

        try:
            with open(vocab_path, "r") as f:
                raw_vocab = json.load(f)
                for key, value in raw_vocab.items():
                    parsed_vocab[int(value)] = key
        except FileNotFoundError as e:
            print(e)
            sys.exit(1)
        except json.JSONDecodeError as e:
            print(e)
            sys.exit(1)
        return parsed_vocab
