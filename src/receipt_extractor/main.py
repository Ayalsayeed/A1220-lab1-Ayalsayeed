"""Command-line interface for processing receipt images."""

import json
import argparse
from typing import Optional

from receipt_extractor import file_io
from receipt_extractor import gpt


def sanitize_amount(value) -> Optional[float]:
    """Sanitize the model's parsed amount.

    - If value is None -> returns None
    - If value is int/float -> returns float(value)
    - If value is a string: strips whitespace, removes leading '$' (and commas),
      then attempts to convert to float. Returns None on failure.
    """
    if value is None:
        return None
    if isinstance(value, (int, float)):
        try:
            return float(value)
        except Exception:
            return None
    if not isinstance(value, str):
        return None

    # Clean string: remove $ and commas, strip
    cleaned = value.strip().replace("$", "").replace(",", "")
    # If it's something like "USD 12.34" try last token
    if cleaned and not (cleaned[0].isdigit() or cleaned[0] in ".-"):
        parts = cleaned.split()
        if parts:
            cleaned = parts[-1]

    try:
        return float(cleaned)
    except ValueError:
        return None


def process_directory(dirpath: str) -> dict:
    """Processes all receipt files in a directory.

    Reads all files in the given directory, encodes each file as base64,
    sends it to the language model to extract fields, sanitizes numeric
    amount fields, and collects the results in a dictionary.

    Args:
        dirpath: Path to the directory containing receipt image files.

    Returns:
        A dictionary mapping each receipt filename to the extracted data
        returned by the language model.
    """
    results = {}
    for name, path in file_io.list_files(dirpath):
        image_b64 = file_io.encode_file(path)
        data = gpt.extract_receipt_data(image_b64)

        # Sanitize numeric amount fields that might be named either "total" or "amount"
        if isinstance(data, dict):
            for k in ("total", "amount"):
                if k in data:
                    data[k] = sanitize_amount(data.get(k))

        results[name] = data
    return results


def main() -> None:
    """Entry point for the command-line interface.

    Parses command-line arguments, processes all receipt images in the
    input directory, calls the language model to extract fields, and
    collects the results into a JSON-serializable dictionary. If the
    --print option is set, prints the JSON to stdout.
    """
    parser = argparse.ArgumentParser()
    parser.add_argument("dirpath")
    parser.add_argument("--print", action="store_true")
    args = parser.parse_args()

    data = process_directory(args.dirpath)
    if args.print:
        print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()

