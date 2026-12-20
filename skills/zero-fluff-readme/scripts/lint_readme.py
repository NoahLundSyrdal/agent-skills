#!/usr/bin/env python3
"""Check Markdown prose and local links without dependencies or network access."""

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit


BAN_LIST = (
    "game changer",
    "cutting edge",
    "revolutionary",
    "seamless",
    "robust",
    "unlock the power",
    "leverage the power",
    "effortlessly",
    "in today's fast-paced world",
    "in the ever-evolving landscape",
    "supercharge",
    "next-level",
)
SLOP = re.compile(
    r"(?<!\w)(?:"
    + "|".join(
        r"[\s\-‐‑–—]+".join(re.escape(word) for word in re.split(r"[ -]", phrase))
        for phrase in BAN_LIST
    ).replace("'", "['’]")
    + r")(?!\w)",
    re.IGNORECASE,
)
FENCE = re.compile(r"^ {0,3}(\x60{3,}|~{3,})(.*)$")
CODE_SPAN = re.compile(r"(?<!\x60)(\x60+)(?!\x60).*?(?<!\x60)\1(?!\x60)")
ATX = re.compile(r"^ {0,3}#{1,6}(?:[ \t]+(.*?)|$)")
SETEXT = re.compile(r"^ {0,3}(?:=+|-+)\s*$")
HTML_ANCHOR = re.compile(
    r"""<[a-z][\w-]*\b[^>]*?\s(?:id|name)\s*=\s*(["'])(.*?)\1""", re.I
)
DESTINATION = r"""(?P<dest><[^>\n]*>|(?:\\.|[^\s()\\]|\((?:\\.|[^\s()\\])*\))+)"""
TITLE = r"""(?:[ \t]+(?:"[^"]*"|'[^']*'|\([^)]*\)))?"""
INLINE = re.compile(
    r"(?<!\\)\[(?:\\.|[^\[\]\\]|\[[^\[\]]*\])*\]\([ \t]*"
    + DESTINATION
    + TITLE
    + r"[ \t]*\)"
)
REFERENCE = re.compile(r"^ {0,3}\[[^\]]+\]:[ \t]*" + DESTINATION + TITLE + r"\s*$")
LINK_LABEL = re.compile(r"!?\[([^\]]+)\](?:\([^)]*\)|\[[^\]]*\])")


def markdown_lines(source):
    fence = None
    for number, line in enumerate(source.splitlines(), 1):
        marker = FENCE.match(line)
        if fence:
            if (
                marker
                and marker[1][0] == fence[0]
                and len(marker[1]) >= len(fence)
                and not marker[2].strip()
            ):
                fence = None
            yield number, ""
        elif marker and (marker[1][0] == "~" or "\x60" not in marker[2]):
            fence = marker[1]
            yield number, ""
        else:
            yield number, line


def heading_slug(label):
    label = LINK_LABEL.sub(r"\1", label)
    label = re.sub(r"</?[a-z][^>]*>", "", label, flags=re.I)
    label = re.sub(r"\s", "-", label.strip().lower())
    return re.sub(r"[^\w-]", "", label)


def markdown_anchors(source):
    explicit = set()
    generated = set()
    previous = ""
    for _, line in markdown_lines(source):
        explicit.update(match[2] for match in HTML_ANCHOR.finditer(line))
        heading = ATX.fullmatch(line)
        if heading:
            title = re.sub(r"[ \t]+#+[ \t]*$", "", heading[1] or "")
        elif previous and SETEXT.fullmatch(line):
            title = previous
        else:
            previous = line.strip() if not line.startswith(("    ", "\t")) else ""
            continue
        previous = ""
        slug = heading_slug(title)
        candidate = slug
        suffix = 1
        while candidate in generated:
            candidate = "{}-{}".format(slug, suffix)
            suffix += 1
        generated.add(candidate)
    return explicit | generated


def check_link(readme, destination, anchor_cache):
    if destination.startswith("<"):
        destination = destination[1:-1]
    destination = re.sub(r"""\\([!"#$%&'()*+,\-./:;<=>?@\[\]\\^_\x60{|}~])""", r"\1", destination)
    try:
        url = urlsplit(destination)
    except ValueError:
        return "invalid link: {}".format(destination)
    if url.scheme or url.netloc or url.path.startswith("/"):
        return None

    target = readme.parent / unquote(url.path) if url.path else readme
    if not target.exists():
        return "missing local target: {}".format(destination)
    if not url.fragment or not target.is_file():
        return None
    if target.suffix.lower() not in {".md", ".markdown"}:
        return None

    key = target.resolve()
    if key not in anchor_cache:
        try:
            anchor_cache[key] = markdown_anchors(target.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeError):
            return "cannot read Markdown anchor target: {}".format(destination)
    if unquote(url.fragment) not in anchor_cache[key]:
        return "missing Markdown anchor: {}".format(destination)
    return None


def lint(readme, anchor_cache):
    source = readme.read_text(encoding="utf-8-sig")
    for number, line in markdown_lines(source):
        if not line.strip() or line.startswith(("    ", "\t")):
            continue
        prose = CODE_SPAN.sub(lambda match: " " * len(match[0]), line)
        reference = REFERENCE.fullmatch(prose)
        links = [reference] if reference else list(INLINE.finditer(prose))
        for link in links:
            finding = check_link(readme, link["dest"], anchor_cache)
            if finding:
                yield number, finding

        if reference:
            continue
        for link in reversed(links):
            start, end = link.span("dest")
            prose = prose[:start] + " " * (end - start) + prose[end:]
        for match in SLOP.finditer(prose):
            yield number, "banned phrase: {}".format(match[0])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("readmes", metavar="README", nargs="+", type=Path)
    args = parser.parse_args(argv)
    exit_code = 0
    anchor_cache = {}
    for readme in args.readmes:
        try:
            for number, finding in lint(readme, anchor_cache):
                print("{}:{}: {}".format(readme, number, finding))
                exit_code = max(exit_code, 1)
        except (OSError, UnicodeError, ValueError) as error:
            print("{}:1: {}".format(readme, error), file=sys.stderr)
            exit_code = 2
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
