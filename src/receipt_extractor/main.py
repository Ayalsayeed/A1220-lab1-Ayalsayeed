zx """Command-line interface for processing receipt images."""

import json
import argparse
from receipt_extractor import file_io
from receipt_extractor import gpt


def process_directory(dirpath: str) -> dict:
    """Processes all receipt files in a directory.

    Reads all files in the given directory, encodes each file as base64,
    sends it to the language model for extraction, and collects the
    results in a dictionary.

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

