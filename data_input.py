"""
data_input.py
--------------
Handles the two Phase 1 input modes:
  1. Manual entry (typed/pasted by the user in the console)
  2. File-based entry (reading Set-Cookie lines from a text file)
"""


def get_manual_input():
    """
    Collects Set-Cookie header lines typed by the user, one per line.
    User types 'done' on its own line to finish.
    Returns a list of raw strings.
    """
    print("\nPaste/type each Set-Cookie header line, one at a time.")
    print("Example: session_id=abc123; Domain=example.com; Path=/; Secure; HttpOnly")
    print("Type 'done' when finished.\n")

    lines = []
    while True:
        entry = input("Set-Cookie line: ").strip()
        if entry.lower() == "done":
            break
        if entry:
            lines.append(entry)
    return lines


def get_file_input(filepath):
    """
    Reads Set-Cookie header lines from a file, one per line.
    Returns a list of raw strings. Returns an empty list (with a message)
    if the file cannot be found or read.
    """
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            lines = [line.rstrip("\n") for line in f if line.strip()]
        print(f"Loaded {len(lines)} line(s) from '{filepath}'.")
        return lines
    except FileNotFoundError:
        print(f"[!] File not found: '{filepath}'")
        return []
    except OSError as e:
        print(f"[!] Could not read file '{filepath}': {e}")
        return []