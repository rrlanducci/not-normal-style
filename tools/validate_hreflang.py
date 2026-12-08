#!/usr/bin/env python3

"""Read-only hreflang and canonical validator for Not Normal Style."""

from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import sys


ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://notnormalstyle.com"

PAGE_PAIRS = {
    "index.html": "pt/index.html",
    "about.html": "pt/sobre.html",
    "services.html": "pt/servicos.html",
    "style-quiz.html": "pt/quiz-de-estilo.html",
    "consultation.html": "pt/consulta.html",
    "privacy.html": "pt/privacidade.html",
}


def public_url(filename: str) -> str:
    if filename == "index.html":
        return f"{ORIGIN}/"

    if filename == "pt/index.html":
        return f"{ORIGIN}/pt/"

    return f"{ORIGIN}/{filename}"


class MetadataParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.in_head = False
        self.head_closed = False
        self.alternates: list[tuple[str, str, bool]] = []
        self.canonicals: list[tuple[str, bool]] = []

    def handle_starttag(
        self,
        tag: str,
        attrs: list[tuple[str, str | None]],
    ) -> None:
        data = {
            key: value if value is not None else ""
            for key, value in attrs
        }

        if tag == "head":
            self.in_head = True
            return

        if tag != "link":
            return

        rel_values = {
            value.lower()
            for value in data.get("rel", "").split()
        }

        if "alternate" in rel_values and data.get("hreflang"):
            self.alternates.append(
                (
                    data["hreflang"],
                    data.get("href", ""),
                    self.in_head,
                )
            )

        if "canonical" in rel_values:
            self.canonicals.append(
                (
                    data.get("href", ""),
                    self.in_head,
                )
            )

    def handle_endtag(self, tag: str) -> None:
        if tag == "head":
            self.in_head = False
            self.head_closed = True


def valid_absolute_https_url(value: str) -> bool:
    split = urlsplit(value)

    return (
        split.scheme == "https"
        and split.netloc == "notnormalstyle.com"
        and bool(split.path)
    )


def parse(filename: str) -> MetadataParser:
    path = ROOT / filename
    parser = MetadataParser()
    parser.feed(path.read_text(encoding="utf-8"))
    parser.close()
    return parser


def validate_page(
    filename: str,
    expected: dict[str, str],
) -> list[str]:
    errors: list[str] = []
    parser = parse(filename)

    if not parser.head_closed:
        errors.append(f"{filename}: no complete <head> section")

    for language, href, inside_head in parser.alternates:
        if not inside_head:
            errors.append(
                f"{filename}: hreflang {language!r} is outside <head>"
            )

        if not valid_absolute_https_url(href):
            errors.append(
                f"{filename}: hreflang {language!r} has invalid URL "
                f"{href!r}"
            )

    actual: dict[str, list[str]] = {}

    for language, href, _ in parser.alternates:
        actual.setdefault(language, []).append(href)

    expected_languages = set(expected)
    actual_languages = set(actual)

    missing = sorted(expected_languages - actual_languages)
    unexpected = sorted(actual_languages - expected_languages)

    if missing:
        errors.append(
            f"{filename}: missing hreflang values: {', '.join(missing)}"
        )

    if unexpected:
        errors.append(
            f"{filename}: unexpected hreflang values: "
            f"{', '.join(unexpected)}"
        )

    for language, expected_href in expected.items():
        values = actual.get(language, [])

        if len(values) != 1:
            errors.append(
                f"{filename}: expected one {language!r} tag, "
                f"found {len(values)}"
            )
            continue

        if values[0] != expected_href:
            errors.append(
                f"{filename}: {language!r} should point to "
                f"{expected_href}, found {values[0]}"
            )

    if len(parser.canonicals) != 1:
        errors.append(
            f"{filename}: expected one canonical link, "
            f"found {len(parser.canonicals)}"
        )
    else:
        canonical, inside_head = parser.canonicals[0]
        expected_canonical = public_url(filename)

        if not inside_head:
            errors.append(f"{filename}: canonical is outside <head>")

        if canonical != expected_canonical:
            errors.append(
                f"{filename}: canonical should be "
                f"{expected_canonical}, found {canonical}"
            )

    return errors

def main() -> int:
    errors: list[str] = []
    passed: list[str] = []

    for english_file, portuguese_file in PAGE_PAIRS.items():
        english_url = public_url(english_file)
        portuguese_url = public_url(portuguese_file)

        expected = {
            "en": english_url,
            "pt-BR": portuguese_url,
            "x-default": english_url,
        }

        english_errors = validate_page(english_file, expected)
        portuguese_errors = validate_page(portuguese_file, expected)

        errors.extend(english_errors)
        errors.extend(portuguese_errors)

        if not english_errors and not portuguese_errors:
            passed.append(
                f"{english_file} <-> {portuguese_file}: "
                "reciprocal hreflang and canonicals are correct"
            )

    print("Hreflang and Canonical Validation")
    print("=================================")
    print(f"Page pairs checked: {len(PAGE_PAIRS)}")
    print()

    if errors:
        print(f"ERRORS ({len(errors)})")
        for error in errors:
            print(f"  [ERROR] {error}")
        print()

    print(f"PASSED CHECKS ({len(passed)})")
    for item in passed:
        print(f"  [PASS] {item}")

    print()

    if errors:
        print("RESULT: FAILED")
        return 1

    print("RESULT: PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
