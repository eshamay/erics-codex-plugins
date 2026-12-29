#!/usr/bin/env python3
# vendored from voice-rules v1.0.0 scripts/check_draft.py via scripts/vendor-into.sh; edit upstream, not here
"""Mechanical draft checks for the voice-rules plugin (stdlib only).

Usage:
    check_draft.py --voice {engineering,exec,personal,slack}
                   [--allow-relative-under HEADING] [--rules PATH] FILE...

Word lists come from rules/banned-phrases.md (Tier 1 and Tier 2 bullets of the
form "- **term / term2** — rationale"). Output: file:line: rule: text.
Exit 1 when any error is reported; warnings never fail the run.
"""
import argparse
import os
import re
import sys

OUTPUT_VOICES = ("engineering", "exec", "personal")
ALL_VOICES = OUTPUT_VOICES + ("slack",)
REQUIRED_FIELDS = ["Author", "Created", "As of", "Audience"]
FORBIDDEN_FIELDS = {"last revised", "last updated", "updated", "date", "compiled"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
BULLET_RE = re.compile(r"^- \*\*(.+?)\*\*\s+—\s")
FIELD_RE = re.compile(r"^\*\*([^*:]+):\*\*\s*(.*)$")


def default_rules_path():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "..", "rules", "banned-phrases.md")


def term_regex(term):
    parts = []
    for ch in term.strip():
        if ch == "-":
            parts.append(r"[-\s]?")
        elif ch.isspace():
            parts.append(r"[-\s]+")
        else:
            parts.append(re.escape(ch))
    return re.compile(r"(?<!\w)" + "".join(parts) + r"(?!\w)", re.IGNORECASE)


def load_tiers(path):
    """Return {1: [(term, regex)], 2: [...]} parsed from the rules file."""
    tiers = {1: [], 2: []}
    current = None
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if line.startswith("## "):
                head = line[3:].strip().lower()
                if head.startswith("tier 1"):
                    current = 1
                elif head.startswith("tier 2"):
                    current = 2
                else:
                    current = None
                continue
            if current is None:
                continue
            m = BULLET_RE.match(line)
            if not m:
                continue
            for term in m.group(1).split(" / "):
                term = term.strip()
                if term:
                    tiers[current].append((term, term_regex(term)))
    return tiers


def frontmatter_end(lines):
    """Index of the first line after YAML frontmatter, or 0."""
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                return i + 1
    return 0


def blank(s):
    return " " * len(s)


def mask_fences(lines):
    """Blank frontmatter and fenced code blocks (line numbers preserved)."""
    out = []
    fm_end = frontmatter_end(lines)
    in_fence = False
    marker = ""
    for i, line in enumerate(lines):
        if i < fm_end:
            out.append(blank(line))
            continue
        stripped = line.lstrip()
        if in_fence:
            out.append(blank(line))
            if stripped.startswith(marker):
                in_fence = False
            continue
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = True
            marker = stripped[:3]
            out.append(blank(line))
            continue
        out.append(line)
    return out


INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
LINK_TARGET_RE = re.compile(r"(\]\()([^)\n]*)(\))")
BARE_URL_RE = re.compile(r"https?://\S+")


def mask_prose(fence_masked):
    """Also blank inline code and URLs, for word matching."""
    out = []
    for line in fence_masked:
        line = INLINE_CODE_RE.sub(lambda m: blank(m.group()), line)
        line = LINK_TARGET_RE.sub(lambda m: m.group(1) + blank(m.group(2)) + m.group(3), line)
        line = BARE_URL_RE.sub(lambda m: blank(m.group()), line)
        out.append(line)
    return out


class Report:
    def __init__(self):
        self.errors = 0
        self.lines = []

    def add(self, path, lineno, rule, text, warning=False):
        if not warning:
            self.errors += 1
        tag = "warn:" + rule if warning else rule
        self.lines.append("%s:%d: %s: %s" % (path, lineno, tag, text))


PATH_RES = [
    re.compile(r"(?<![\w:./~-])(~/|/Users/|/home/|/tmp/)"),
    re.compile(r"(?<!\w)[A-Za-z]:\\"),
    re.compile(r"(?<!\w)[A-Za-z]:/(?!/)"),
]
REL_LINK_RE = re.compile(r"\]\((\.{1,2}/[^)\s]*)\)")
SLACK_MRKDWN_RE = re.compile(r"<https?://[^>|\s]+\|[^>]*>")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")


def check_words(path, prose, tiers, voice, rep):
    active = [(1, tiers[1])]
    if voice in OUTPUT_VOICES:
        active.append((2, tiers[2]))
    for i, line in enumerate(prose, 1):
        if not line.strip():
            continue
        for tier, items in active:
            for term, rx in items:
                if rx.search(line):
                    rep.add(path, i, "tier%d" % tier, "banned word '%s': %s" % (term, line.strip()[:100]))


def check_links_and_paths(path, fence_masked, prose, allow_under, rep):
    current_heading = ""
    for i, line in enumerate(fence_masked, 1):
        hm = HEADING_RE.match(line)
        if hm:
            current_heading = hm.group(2).strip()
        if "[[" in prose[i - 1]:
            rep.add(path, i, "wikilink", "[[ outside frontmatter: " + line.strip()[:100])
        for rx in PATH_RES:
            if rx.search(line):
                rep.add(path, i, "local-path", "local filesystem path: " + line.strip()[:100])
                break
        for m in REL_LINK_RE.finditer(line):
            if allow_under and current_heading.lower() == allow_under.lower():
                continue
            rep.add(path, i, "relative-link", "relative link target " + m.group(1))


def check_headings(path, fence_masked, voice, rep):
    for i, line in enumerate(fence_masked, 1):
        hm = HEADING_RE.match(line)
        if not hm:
            continue
        level = len(hm.group(1))
        text = hm.group(2)
        if voice in OUTPUT_VOICES and level == 2 and len(text.split()) > 6:
            rep.add(path, i, "h2-length", "H2 over 6 words (%d): %s" % (len(text.split()), text))
        if voice == "exec" and level == 3:
            rep.add(path, i, "exec-h3", "### heading not allowed in exec voice: " + text)


def check_slack(path, prose, rep):
    for i, line in enumerate(prose, 1):
        if SLACK_MRKDWN_RE.search(line):
            rep.add(path, i, "slack-link", "use [text](url), not <url|text>: " + line.strip()[:100])


def check_header(path, fence_masked, rep):
    h1 = None
    for i, line in enumerate(fence_masked):
        if re.match(r"^# \S", line):
            h1 = i
            break
    if h1 is None:
        rep.add(path, 1, "header", "no H1 title found, so no header block can be checked")
        return
    j = h1 + 1
    while j < len(fence_masked) and not fence_masked[j].strip():
        j += 1
    block = []
    while j < len(fence_masked) and fence_masked[j].strip():
        raw = fence_masked[j]
        body = re.sub(r"^\s*>\s?", "", raw).strip()
        if not re.match(r"^\[!\w+\]$", body):
            block.append((j + 1, body))
        j += 1
    fields = [(n, FIELD_RE.match(b), b) for n, b in block]
    fields = [(n, m, b) for n, m, b in fields if m]
    if not fields:
        rep.add(path, h1 + 1, "header", "missing metadata header block under the H1")
        return
    names = [m.group(1).strip() for _, m, _ in fields]
    if names[:4] != REQUIRED_FIELDS:
        rep.add(path, fields[0][0], "header",
                "fields must start Author, Created, As of, Audience in that order; found: " + ", ".join(names))
    for n, m, b in fields:
        name = m.group(1).strip()
        if name.lower() in FORBIDDEN_FIELDS:
            rep.add(path, n, "header", "field '%s' is not allowed; use Created and As of" % name)
        if name in ("Created", "As of"):
            value = re.sub(r"<br>\s*$", "", m.group(2)).strip()
            if not DATE_RE.match(value):
                rep.add(path, n, "header", "%s must be YYYY-MM-DD, found '%s'" % (name, value))
    for idx, (n, m, b) in enumerate(fields):
        last = idx == len(fields) - 1
        has_br = b.rstrip().endswith("<br>")
        if not last and not has_br:
            rep.add(path, n, "header", "field line must end with <br>: " + b[:60])
        if last and has_br:
            rep.add(path, n, "header", "last field line must not end with <br>")


SENT_SPLIT_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z`\[*(\"'])")
ABBREV_RE = re.compile(r"\b(e\.g|i\.e|vs|etc|approx|cf)\.", re.IGNORECASE)


def sentences(text):
    text = ABBREV_RE.sub(lambda m: m.group(0).replace(".", ""), text)
    return [s for s in SENT_SPLIT_RE.split(text) if s.strip()]


def check_warnings(path, prose, rep):
    important = 0
    for i, line in enumerate(prose, 1):
        if "[!IMPORTANT]" in line:
            important += 1
            if important == 2:
                rep.add(path, i, "important-callouts", "more than one [!IMPORTANT] callout", warning=True)
        m = re.match(r"^\s*(?:[-*+]|\d+[.)])\s+(.*)$", line)
        if m and len(sentences(m.group(1))) > 2:
            rep.add(path, i, "bullet-length", "bullet over 2 sentences: " + m.group(1)[:80], warning=True)
        for s in sentences(line):
            if s.count("—") > 1:
                rep.add(path, i, "em-dash", "more than one em-dash in a sentence: " + s.strip()[:80], warning=True)
                break


def check_file(path, voice, tiers, allow_under, rep):
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    fence_masked = mask_fences(lines)
    prose = mask_prose(fence_masked)
    check_words(path, prose, tiers, voice, rep)
    check_links_and_paths(path, fence_masked, prose, allow_under, rep)
    check_headings(path, fence_masked, voice, rep)
    if voice == "slack":
        check_slack(path, fence_masked, rep)
    if voice in OUTPUT_VOICES:
        check_header(path, fence_masked, rep)
    check_warnings(path, prose, rep)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Mechanical checks for a voice-rules draft.")
    ap.add_argument("--voice", required=True, choices=ALL_VOICES)
    ap.add_argument("--allow-relative-under", metavar="HEADING", default=None,
                    help="skip relative-link errors under this heading")
    ap.add_argument("--rules", metavar="PATH", default=None,
                    help="banned-phrases.md to read (default: ../rules/banned-phrases.md)")
    ap.add_argument("files", nargs="+", metavar="FILE")
    args = ap.parse_args(argv)

    rules_path = args.rules or default_rules_path()
    try:
        tiers = load_tiers(rules_path)
    except OSError as exc:
        print("check_draft: cannot read rules file %s: %s" % (rules_path, exc), file=sys.stderr)
        return 2
    if not tiers[1]:
        print("check_draft: no Tier 1 terms parsed from %s" % rules_path, file=sys.stderr)
        return 2

    rep = Report()
    for f in args.files:
        try:
            check_file(f, args.voice, tiers, args.allow_relative_under, rep)
        except OSError as exc:
            print("check_draft: cannot read %s: %s" % (f, exc), file=sys.stderr)
            return 2
    for line in rep.lines:
        print(line)
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main())
