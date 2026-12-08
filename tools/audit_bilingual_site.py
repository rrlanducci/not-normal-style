#!/usr/bin/env python3

"""
Read-only bilingual parity audit for Not Normal Style.

Checks:
- Expected English and Portuguese pages exist
- Correct <html lang> values
- One EN | PT selector per page
- Correct equivalent-page destination
- Current language state
- Local href/src destinations
- Duplicate HTML IDs
- Important form-field parity
- Suspicious malformed attributes

This script never modifies website files.
"""

from __future__ import annotations

from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import sys


ROOT = Path(__file__).resolve().parents[1]

PAGE_PAIRS = {
    "index.html": "pt/index.html",
    "about.html": "pt/sobre.html",
    "services.html": "pt/servicos.html",
    "style-quiz.html": "pt/quiz-de-estilo.html",
    "consultation.html": "pt/consulta.html",
    "privacy.html": "pt/privacidade.html",
}

PT_TO_EN = {
    "pt/index.html": "../index.html",
    "pt/sobre.html": "../about.html",
    "pt/servicos.html": "../services.html",
    "pt/quiz-de-estilo.html": "../style-quiz.html",
    "pt/consulta.html": "../consultation.html",
    "pt/privacidade.html": "../privacy.html",
}

IGNORED_SCHEMES = {
    "http",
    "https",
    "mailto",
    "tel",
    "data",
    "javascript",
}


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)

        self.html_lang: str | None = None
        self.ids: list[str] = []
        self.hrefs: list[str] = []
        self.sources: list[str] = []
        self.form_fields: list[tuple[str, str]] = []

        self.language_switch_count = 0
        self.in_language_switch = False
        self.language_switch_depth = 0

        self.switch_links: list[dict[str, str]] = []
        self.switch_current: list[dict[str, str]] = []

    @staticmethod
    def attributes(attrs: list[tuple[str, str | None]]) -> dict[str, str]:
        return {
            key: value if value is not None else ""
            for key, value in attrs
        }

    def handle_starttag(
        self,
        tag: str,
        attrs: list[tuple[str, str | None]],
    ) -> None:
        data = self.attributes(attrs)
        classes = set(data.get("class", "").split())

        if tag == "html":
            self.html_lang = data.get("lang")

        element_id = data.get("id")
        if element_id:
            self.ids.append(element_id)

        if tag == "div" and "language-switch" in classes:
            self.language_switch_count += 1
            self.in_language_switch = True
            self.language_switch_depth = 1
        elif self.in_language_switch:
            self.language_switch_depth += 1

        if tag == "a":
            href = data.get("href", "")
            if href:
                self.hrefs.append(href)

            if self.in_language_switch:
                self.switch_links.append(data)

        if tag in {"img", "script", "source", "iframe", "video", "audio"}:
            src = data.get("src", "")
            if src:
                self.sources.append(src)

            srcset = data.get("srcset", "")
            if srcset:
                for candidate in srcset.split(","):
                    candidate_url = candidate.strip().split(" ")[0]
                    if candidate_url:
                        self.sources.append(candidate_url)

        if tag == "link":
            href = data.get("href", "")
            if href:
                self.sources.append(href)

        if tag in {"input", "select", "textarea", "button"}:
            name = data.get("name")
            field_type = data.get("type", tag)

            if name:
                self.form_fields.append((field_type, name))

        if (
            self.in_language_switch
            and "aria-current" in data
        ):
            self.switch_current.append(data)

    def handle_startendtag(
        self,
        tag: str,
        attrs: list[tuple[str, str | None]],
    ) -> None:
        self.handle_starttag(tag, attrs)

        if self.in_language_switch:
            self.language_switch_depth -= 1

    def handle_endtag(self, tag: str) -> None:
        if self.in_language_switch:
            self.language_switch_depth -= 1

            if self.language_switch_depth <= 0:
                self.in_language_switch = False
                self.language_switch_depth = 0


class Audit:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.passed: list[str] = []

    def error(self, filename: str, message: str) -> None:
        self.errors.append(f"{filename}: {message}")

    def warning(self, filename: str, message: str) -> None:
        self.warnings.append(f"{filename}: {message}")

    def pass_check(self, filename: str, message: str) -> None:
        self.passed.append(f"{filename}: {message}")


def parse_page(relative_path: str, audit: Audit) -> PageParser | None:
    path = ROOT / relative_path

    if not path.is_file():
        audit.error(relative_path, "file is missing")
        return None

    text = path.read_text(encoding="utf-8")
    parser = PageParser()

    try:
        parser.feed(text)
        parser.close()
    except Exception as error:
        audit.error(relative_path, f"HTML parser error: {error}")
        return None

    suspicious_patterns = {
        "class(": 'contains suspicious malformed pattern "class("',
        "href(": 'contains suspicious malformed pattern "href("',
        "src(": 'contains suspicious malformed pattern "src("',
        "id(": 'contains suspicious malformed pattern "id("',
    }

    for pattern, message in suspicious_patterns.items():
        if pattern in text:
            audit.error(relative_path, message)

    return parser


def normalise_relative_target(page: str, target: str) -> str | None:
    split = urlsplit(target)

    if split.scheme.lower() in IGNORED_SCHEMES:
        return None

    if target.startswith("//"):
        return None

    path_part = unquote(split.path)

    if not path_part:
        return None

    if path_part.startswith("/"):
        resolved = ROOT / path_part.lstrip("/")
    else:
        resolved = (ROOT / page).parent / path_part

    try:
        relative = resolved.resolve().relative_to(ROOT.resolve())
    except ValueError:
        return None

    return relative.as_posix()


def check_local_destinations(
    filename: str,
    parser: PageParser,
    audit: Audit,
) -> None:
    broken: list[str] = []

    for target in parser.hrefs + parser.sources:
        resolved = normalise_relative_target(filename, target)

        if resolved is None:
            continue

        candidate = ROOT / resolved

        if candidate.is_dir():
            candidate = candidate / "index.html"

        if not candidate.exists():
            broken.append(target)

    if broken:
        for target in sorted(set(broken)):
            audit.error(filename, f"missing local destination: {target}")
    else:
        audit.pass_check(filename, "local href/src destinations exist")


def check_duplicate_ids(
    filename: str,
    parser: PageParser,
    audit: Audit,
) -> None:
    duplicates = sorted(
        element_id
        for element_id, count in Counter(parser.ids).items()
        if count > 1
    )

    if duplicates:
        audit.error(
            filename,
            "duplicate IDs: " + ", ".join(duplicates),
        )
    else:
        audit.pass_check(filename, "no duplicate IDs")


def check_language_switch(
    filename: str,
    parser: PageParser,
    expected_lang: str,
    expected_target: str,
    audit: Audit,
) -> None:
    if parser.html_lang != expected_lang:
        audit.error(
            filename,
            f'expected html lang="{expected_lang}", '
            f'found "{parser.html_lang}"',
        )
    else:
        audit.pass_check(filename, f'html lang="{expected_lang}"')

    if parser.language_switch_count != 1:
        audit.error(
            filename,
            "expected one language selector, "
            f"found {parser.language_switch_count}",
        )
        return

    matching_links = [
        link
        for link in parser.switch_links
        if link.get("href") == expected_target
    ]

    if len(matching_links) != 1:
        found = [
            link.get("href", "")
            for link in parser.switch_links
        ]
        audit.error(
            filename,
            f"expected counterpart {expected_target}; found {found}",
        )
    else:
        audit.pass_check(
            filename,
            f"counterpart link is {expected_target}",
        )

    if len(parser.switch_current) != 1:
        audit.error(
            filename,
            "expected exactly one current-language marker",
        )
    else:
        current = parser.switch_current[0]
        if current.get("aria-current") != "true":
            audit.error(
                filename,
                'current language must use aria-current="true"',
            )
        else:
            audit.pass_check(
                filename,
                "current language is identified",
            )


def check_form_parity(
    english_file: str,
    portuguese_file: str,
    english: PageParser,
    portuguese: PageParser,
    audit: Audit,
) -> None:
    english_fields = Counter(english.form_fields)
    portuguese_fields = Counter(portuguese.form_fields)

    if english_fields != portuguese_fields:
        only_english = list((english_fields - portuguese_fields).elements())
        only_portuguese = list((portuguese_fields - english_fields).elements())

        if only_english:
            audit.error(
                portuguese_file,
                f"form fields missing from PT version: {only_english}",
            )

        if only_portuguese:
            audit.error(
                english_file,
                f"form fields missing from EN version: {only_portuguese}",
            )
    elif english_fields:
        audit.pass_check(
            f"{english_file} <-> {portuguese_file}",
            "form controls match",
        )


def main() -> int:
    audit = Audit()
    parsed: dict[str, PageParser] = {}

    for english_file, portuguese_file in PAGE_PAIRS.items():
        english = parse_page(english_file, audit)
        portuguese = parse_page(portuguese_file, audit)

        if english is not None:
            parsed[english_file] = english
            check_language_switch(
                english_file,
                english,
                "en",
                portuguese_file,
                audit,
            )
            check_duplicate_ids(english_file, english, audit)
            check_local_destinations(english_file, english, audit)

        if portuguese is not None:
            parsed[portuguese_file] = portuguese
            check_language_switch(
                portuguese_file,
                portuguese,
                "pt-BR",
                PT_TO_EN[portuguese_file],
                audit,
            )
            check_duplicate_ids(portuguese_file, portuguese, audit)
            check_local_destinations(portuguese_file, portuguese, audit)

        if english is not None and portuguese is not None:
            check_form_parity(
                english_file,
                portuguese_file,
                english,
                portuguese,
                audit,
            )

    print("Bilingual Site Audit")
    print("====================")
    print(f"Page pairs: {len(PAGE_PAIRS)}")
    print(f"Pages checked: {len(parsed)}")
    print()

    if audit.errors:
        print(f"ERRORS ({len(audit.errors)})")
        for item in audit.errors:
            print(f"  [ERROR] {item}")
        print()

    if audit.warnings:
        print(f"WARNINGS ({len(audit.warnings)})")
        for item in audit.warnings:
            print(f"  [WARN] {item}")
        print()

    print(f"PASSED CHECKS ({len(audit.passed)})")
    for item in audit.passed:
        print(f"  [PASS] {item}")

    print()
    if audit.errors:
        print("RESULT: FAILED")
        return 1

    print("RESULT: PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
