"""Check the tutorial opening only. Run alongside the shared voice checker."""

import argparse
from pathlib import Path
import re
import sys


def check(path):
    # The shared checker validates the title and metadata values. Check their
    # position here so a later heading cannot hide an example-first opening.
    lines = iter((n, line.strip()) for n, line in
                 enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
                 if line.strip())
    for prefix in ("# ", "**Author:**", "**Created:**", "**As of:**", "**Audience:**"):
        number, line = next(lines, (1, ""))
        if not line.startswith(prefix):
            return number, "expected title and four metadata fields before Introduction"
    number, heading = next(lines, (number + 1, ""))
    if heading != "## Introduction":
        return number, "expected ## Introduction immediately after the header"
    number, first = next(lines, (number + 1, ""))
    if not any(c.isalpha() for c in first) or re.match(
        r"^(?:#|```|~~~|[|>]|<!--|!\[|\[\^|(?:[-*+]|\d+[.)])\s)", first
    ):
        return number, "begin Introduction with a paragraph of orientation"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tutorial", type=Path)
    path = parser.parse_args().tutorial
    try:
        finding = check(path)
    except (OSError, UnicodeError) as error:
        print(error, file=sys.stderr)
        return 2
    if finding:
        line, message = finding
        print(f"{path}:{line}: introduction: {message}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
