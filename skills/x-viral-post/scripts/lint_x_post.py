#!/usr/bin/env python3
"""Lint copy-ready X posts from a UTF-8 file or stdin; no network required."""

from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import urlsplit


LIMIT = 280
URL_WEIGHT = 23
X_HOSTS = ("x.com", "twitter.com", "pic.x.com", "pic.twitter.com")
SEPARATOR = re.compile(r"(?m)^[ \t]*---[ \t]*$")
URL = re.compile(
    r"(?<![\w@./-])(?:https?://[^\s<>\"“”`]+|"
    r"(?:(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)\.)+"
    r"(?:com|org|net|io|ai|dev|app|co|me|edu|gov|xyz|gg|uk|de|fr|ly|to|so|info|tech)"
    r"(?![\w-]|\.\w)(?:[/?#][^\s<>\"“”`]*)?)",
    re.IGNORECASE,
)
OPENERS = re.compile(
    r"^(?:[🧵\s]+|\d+/\d+(?:[.):])?\s+|\d+[.):]\s*)*"
    r"(?P<phrase>here(?:['’]s| is) (?:a|the) thread|(?:a )?thread(?=\s*[:🧵]|$)|"
    r"unpopular opinion|hot take|stop scrolling|nobody is talking about this|"
    r"i(?:['’]m| am) (?:thrilled|excited) to (?:announce|share)|"
    r"let that sink in|buckle up|in today['’]s fast.paced world)\b",
    re.IGNORECASE,
)
BUZZWORDS = re.compile(
    r"\b(?:game[\s\-‐‑–—]+changer|game[\s\-‐‑–—]+changing|"
    r"revolutionary|unlock the power of|delve into|next[\s\-‐‑–—]+level)\b",
    re.IGNORECASE,
)
DETAIL = re.compile(
    r"`[^`\n]+`|(?<!\w)--[a-z][\w-]*|\b[\w-]+\.(?:py|rs|go|ts|js|toml|json|wasm)\b|"
    r"\b\d+(?:\.\d+)?\s*(?:%|×|x\b|ms\b|µs\b|ns\b|s\b|[kmg]i?b\b|"
    r"rows?\b|requests?\b|seconds?\b|minutes?\b|tests?\b)",
    re.IGNORECASE,
)
OUTCOME = re.compile(
    r"\b(?:broke|built|caught|cut|drop(?:ped)?|fail(?:ed|s)?|fix(?:ed|es)?|found|moved?|pass(?:es)?|"
    r"removed?|replaced?|reproduced?|runs?|saved?|ships?|shipped|skips?|stall(?:ed|s)?|"
    r"stops?|switched?|traces?|went|works?|writes?)\b|→",
    re.IGNORECASE,
)
EMOJI_BASE = r"[\u2600-\u27BF\U0001F000-\U0001FAFF©®™‼⁉]"
EMOJI_PART = EMOJI_BASE + r"\uFE0F?[\U0001F3FB-\U0001F3FF]?"
EMOJI_SEQUENCE = re.compile(
    r"[0-9#*]\uFE0F?\u20E3|[\U0001F1E6-\U0001F1FF]{2}|"
    r"\U0001F3F4[\U000E0020-\U000E007E]+\U000E007F|"
    + EMOJI_PART + r"(?:\u200D" + EMOJI_PART + r")+|"
    + EMOJI_BASE + r"(?:\uFE0F[\U0001F3FB-\U0001F3FF]?|[\U0001F3FB-\U0001F3FF])"
)


def urls(text: str):
    for match in URL.finditer(text):
        start = match.start()
        address = match.group().rstrip(".,!?:;'")
        for opening, closing in ("()", "[]", "{}"):
            while address.endswith(closing) and address.count(closing) > address.count(opening):
                address = address[:-1].rstrip(".,!?:;'")
        try:
            host = urlsplit(address if "://" in address else "//" + address).hostname
        except ValueError:
            continue
        if host:
            yield start, start + len(address), host.lower().rstrip(".")


def text_weight(text: str) -> int:
    def codepoint_weight(char: str) -> int:
        point = ord(char)
        return 1 if (
            point <= 0x10FF
            or 0x2000 <= point <= 0x200D
            or 0x2010 <= point <= 0x201F
            or 0x2032 <= point <= 0x2037
        ) else 2

    # U+1100 costs two and cannot otherwise match a sequence; use it as a sentinel.
    return sum(map(codepoint_weight, EMOJI_SEQUENCE.sub("\u1100", text)))


def weighted_length(text: str) -> int:
    total = end = 0
    for start, stop, _ in urls(text):
        total += text_weight(text[end:start]) + URL_WEIGHT
        end = stop
    return total + text_weight(text[end:])


def without_links(text: str) -> str:
    for start, stop, _ in reversed(list(urls(text))):
        text = text[:start] + " " + text[stop:]
    return text


def style_flags(text: str) -> list[str]:
    flags = []
    if opener := OPENERS.match(text):
        flags.append(f"generic opener: {opener['phrase']!r}; open with the result or failure")
    if buzzword := BUZZWORDS.search(without_links(text)):
        flags.append(f"hype phrase: {buzzword[0]!r}; replace it with evidence")
    return flags


def hook_checks(first_line: str) -> dict[str, bool]:
    words = without_links(first_line)
    return {
        "1–90 weighted chars": 0 < weighted_length(first_line) <= 90,
        "no stock phrasing": not style_flags(first_line),
        "has a metric or literal artifact": bool(DETAIL.search(words)),
        "has an action/result verb": bool(OUTCOME.search(words)),
    }


def lint(source: str) -> int:
    draft = unicodedata.normalize("NFC", source.lstrip("\ufeff").replace("\r\n", "\n"))
    posts = [part.strip() for part in SEPARATOR.split(draft)]
    invalid = False
    for number, post in enumerate(posts, 1):
        if not post:
            print(f"ERROR: post #{number} is empty")
            invalid = True
            continue
        length = weighted_length(post)
        print(f"Post #{number}: {length}/{LIMIT} weighted chars")
        if length > LIMIT:
            print(f"ERROR: post #{number} exceeds {LIMIT} by {length - LIMIT}")
            invalid = True
        if number == 1:
            hook = hook_checks(post.splitlines()[0])
            print(f"Hook: {sum(hook.values())}/{len(hook)}")
            for label, passed in hook.items():
                print(f"  {'+' if passed else '-'} {label}")
            if any(host not in X_HOSTS for _, _, host in urls(post)):
                print("WARN: post #1 has an external link; consider moving it to a reply")
        for flag in style_flags(post):
            print(f"WARN: post #{number} {flag}")
    return int(invalid)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("draft", nargs="?", default="-", help="UTF-8 draft file (default: stdin)")
    args = parser.parse_args()
    try:
        source = sys.stdin.read() if args.draft == "-" else Path(args.draft).read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        parser.error(str(exc))
    return lint(source)


if __name__ == "__main__":
    raise SystemExit(main())
