"""Check Learning documents with the bundled engineering rules and local figure policy."""

import argparse
from itertools import groupby
from pathlib import Path
import re
import sys
from urllib.parse import unquote

# Use the adjacent vendored checker even when invoked with python -I.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_draft


DECISION_HEADING = "When to Use It and When to Avoid It"
DESTINATION = r'\s*(<[^>]*>|[^\s)]+)'
BLOCKQUOTE = re.compile(r'^(?: {0,3}>[ \t]?)+')
BRACKETS = re.compile(r'\\.|\[|\]')
INLINE = re.compile(r'\]\(' + DESTINATION)
# A definition can start inside nested list items and blockquotes.
LIST_MARKER = r'(?:[-+*]|[0-9]{1,9}[.)])[ \t]'
DEFINITION = re.compile(
    r'^(?: {0,3}(?:' + LIST_MARKER + r'|>))*'
    r' {0,3}\[([^^\]][^\]]*)\]:' + DESTINATION
)
REFERENCE = re.compile(r'\[([^\[\]]*)\]')
CODE_SPAN = re.compile(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)", re.S)
FALLBACK = re.compile(
    r"\b(?:SVG\s+fallback|fallback\s+SVG|Scalable\s+Vector\s+Graphics\s+\(SVG\)\s+fallback)\b",
    re.I,
)


class TutorialReport(check_draft.Report):
    def add(self, path, lineno, rule, text, warning=False):
        expected = f"H2 over 6 words ({len(DECISION_HEADING.split())}): {DECISION_HEADING}"
        if rule == "h2-length" and text == expected:
            return
        super().add(path, lineno, rule, text, warning)


def reference_key(label):
    return " ".join(label.casefold().split())


def paragraph_links(text, definitions):
    """Resolve inline and reference destinations after the same balanced label."""
    openings = []
    consumed = 0
    for token in BRACKETS.finditer(text):
        if token.start() < consumed:
            continue
        if token.group() == "[":
            openings.append(token.start())
            continue
        if token.group() != "]" or not openings:
            continue

        start = openings.pop()
        inline = INLINE.match(text, token.start())
        if inline:
            target = inline.group(1)
            end = inline.end()
        elif definitions:
            ref = REFERENCE.match(text, token.end())
            label = ref.group(1) if ref else ""
            target = definitions.get(reference_key(label or text[start + 1:token.start()]))
            if not target:
                continue
            end = ref.end() if ref else token.end()
        else:
            continue

        # The reference identifier belongs to this link, even for an image.
        consumed = end
        image = start > 0 and text[start - 1] == "!"
        if image:
            start -= 1
        yield start, end, image, target


def mask_link_fences(lines):
    """Keep quoted definitions visible, but limit quoted code to its own block."""
    masked = check_draft.mask_fences(lines)
    for quoted, block in groupby(masked, key=lambda line: bool(BLOCKQUOTE.match(line))):
        if quoted:
            yield from check_draft.mask_fences([BLOCKQUOTE.sub("", line) for line in block])
        else:
            yield from block


def markdown_links(lines):
    """Read links in paragraph order, retaining the opening line for diagnostics."""
    definitions = {}
    paragraphs = []
    block = []
    masked = list(mask_link_fences(lines)) + [""]
    for number, line in enumerate(masked, 1):
        definition = DEFINITION.match(line)
        if not definition and line.rstrip().endswith("]:"):
            # A reference destination may start on the very next line.
            definition = DEFINITION.match(line + "\n" + masked[number])
            if definition:
                masked[number] = ""  # Keep subsequent source line numbers intact.
        if definition:
            label, target = definition.groups()
            definitions.setdefault(reference_key(label), target)
        if definition or not line.strip():
            if block:
                paragraphs.append((number - len(block), "\n".join(block)))
                block = []
        else:
            block.append(line)

    for index, (first, text) in enumerate(paragraphs):
        # Mask inline code across soft breaks without shifting any line numbers.
        text = CODE_SPAN.sub(lambda m: "\n" * m.group().count("\n"), text)
        links = paragraph_links(text, definitions)
        for start, end, image, target in sorted(links):
            number = first + text.count("\n", 0, start)
            caption = text[end:].lstrip(") \t\n")
            if not caption and index + 1 < len(paragraphs):
                caption = paragraphs[index + 1][1]
            yield number, image, target.strip("<>"), caption


def check_figure_links(path, report):
    # Only a paired embed or labeled fallback establishes a diagram in the draft.
    # The delivery review checks actual files without trusting Markdown as an inventory.
    lines = path.read_text(encoding="utf-8").splitlines()
    diagrams = set()
    svg_links = []
    pending = None
    for number, image, target, caption in markdown_links(lines):
        if image:
            pending = None
        if target.startswith("#") or re.match(r"https?://", target, re.I):
            continue
        local = unquote(target)
        parts = local.split("/")
        if (len(parts) > 1 and all(part not in ("", ".", "..") for part in parts)
                and not re.search(r"[:\\?#\x00-\x1f]", local)):
            if local.endswith(".svg"):
                svg_links.append((number, local))
                if image:
                    if FALLBACK.search(caption.split('![', 1)[0]):
                        diagrams.add(local)
                    else:
                        pending = local
                continue
            if not image and pending and local == pending.removesuffix(".svg") + ".excalidraw":
                diagrams.add(pending)
                pending = None
                continue
        report.add(path, number, "local-link",
                   "Use a bundled SVG or the matching editable scene for the preceding figure.")

    for number, local in svg_links:
        if local not in diagrams:
            report.add(path, number, "local-link",
                       "Embed the diagram and link its matching scene or label the SVG fallback.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", type=Path)
    parser.add_argument("--kind", choices=("tutorial", "knowledge-base", "challenge"),
                        default="tutorial")
    args = parser.parse_args()
    report = TutorialReport() if args.kind == "tutorial" else check_draft.Report()
    try:
        tiers = check_draft.load_tiers(check_draft.default_rules_path())
        if not all(tiers.values()):
            print("Learning requires both tiers of the banned phrase list.", file=sys.stderr)
            return 2
        check_draft.check_file(args.document, "engineering", tiers, None, report)
        check_figure_links(args.document, report)
    except OSError as error:
        print(error, file=sys.stderr)
        return 2
    for finding in report.lines:
        print(finding)
    return int(report.errors > 0)


if __name__ == "__main__":
    sys.exit(main())
