"""Utility functions for reading and encoding receipt files from disk."""

# file_io.py
import os
import base64

def encode_file(path: str) -> str:
    """Encodes a file as a base64 string.

    Args:
        path: Path to the file to encode.

    Returns:
        A base64-encoded string representing the file contents.
    """
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")
def list_files(dirpath: str):
    """Lists files in a directory.

    Args:
        dirpath: Path to the directory to scan.

    Yields:
        Tuples containing the filename and full file path.
    """

    for name in os.listdir(dirpath):
        path = os.path.join(dirpath, name)
        if os.path.isfile(path):
            yield name, path

