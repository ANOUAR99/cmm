import argparse
import json
from src.file_io import load_function_definition, load_input_prompts
from src.llm_manager import LLMManager
from src.decoder import ConstrainedDecoder


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Call Me Maybe - Constrained LLM Decoder")

    parser.add_argument(
        "--input",
        type=str,
        default="data/input/function_calling_tests.json",
        help="Path to the input prompts JSON file."
    )

    parser.add_argument(
        "--functions_definition",
        type=str,
        default="data/input/function_definitions.json",
        help="Path to functions_definition argument"
    )

    parser.add_argument(
        "--output",
        type=str,
        default="data/output/function_calling_results.json",
        help="Path to the output"
    )

    return parser.parse_args()


def main():
    args = parse_arguments()
    print(args.functions_definition)
    print(args.input)
    print(args.output)
    print("--- Testing File IO ---")
    my_func = load_function_definition(args.functions_definition)
    my_func2 = load_input_prompts(args.input)

    print(f"Successfully loaded {len(my_func)} functions.")
    print(f"The first function's name is: {my_func[0].name}")
    print(f"The first function's description is: {my_func[0].description}")
    print(f"The first function's name is: {my_func2[0].prompt}")

    print("\n--- Testing LLM Manager ---")
    llm = LLMManager()

    decoder = ConstrainedDecoder(llm_manager=llm, function_list=my_func)

    results = []
    for i, prom in enumerate(my_func2):

        json_string = decoder.generate(prom.prompt)
        try:
            prediction_dict = json.loads(json_string)
        except json.JSONDecodeError:
            prediction_dict = {"name": "error"}

        safe_id = getattr(prom, "id", f"test_{i}")

        results.append({
            "id": safe_id,
            "prediction": prediction_dict
        })
    with open(args.output, "w") as f:
        json.dump(results, f, indent=4)

    print(f"\nDone! Results successfully saved to {args.output}")


if __name__ == "__main__":
    main()
