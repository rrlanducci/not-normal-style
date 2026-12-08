#!/usr/bin/env python3

"""
Read-only internal link and asset validator for Not Normal Style.

The validator checks every tracked HTML file for:

- Broken local page links
- Broken image, script, stylesheet and media references
- Missing internal anchors
- Missing same-page anchors
- Duplicate IDs
- Empty href/src values
- Paths that escape the repository
- srcset destinations

External HTTP/HTTPS destinations are listed but are not contacted.
No files are modified.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import posixpath
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]

EXTERNAL_SCHEMES = {
    "http",
    "https",
    "mailto",
    "tel",
    "sms",
    "whatsapp",
    "data",
    "javascript",
}

REFERENCE_ATTRIBUTES = {
    "a": ("href",),
    "area": ("href",),
    "audio": ("src",),
    "embed": ("src",),
    "form": ("action",),
    "iframe": ("src",),
    "img": ("src", "srcset"),
    "input": ("src",),
    "link": ("href",),
    "object": ("data",),
    "script": ("src",),
    "source": ("src", "srcset"),
    "track": ("src",),
    "video": ("src", "poster"),
}


@dataclass(frozen=True)
class Reference:
    source_file: str
    line: int
    tag: str
    attribute: str
    target: str


@dataclass
class ParsedPage:
    ids: list[str]
    references: list[Reference]


class LinkParser(HTMLParser):
    def __init__(self, source_file: str) -> None:
        super().__init__(convert_charrefs=True)
        self.source_file = source_file
        self.ids: list[str] = []
        self.references: list[Reference] = []

    @staticmethod
    def normalise_attributes(
        attrs: list[tuple[str, str | None]],
    ) -> dict[str, str | None]:
        return dict(attrs)

    def record_reference(
        self,
        tag: str,
        attribute: str,
        target: str,
    ) -> None:
        self.references.append(
            Reference(
                source_file=self.source_file,
                line=self.getpos()[0],
                tag=tag,
                attribute=attribute,
                target=target.strip(),
            )
        )

    def handle_starttag(
        self,
        tag: str,
        attrs: list[tuple[str, str | None]],
    ) -> None:
        data = self.normalise_attributes(attrs)

        element_id = data.get("id")
        if element_id:
            self.ids.append(element_id)

        for attribute in REFERENCE_ATTRIBUTES.get(tag, ()):
            if attribute not in data:
                continue

            value = data.get(attribute)

            if value is None:
                self.record_reference(tag, attribute, "")
                continue

            if attribute == "srcset":
                for candidate in value.split(","):
                    candidate = candidate.strip()

                    if not candidate:
                        continue

                    target = candidate.split()[0]
                    self.record_reference(tag, attribute, target)
            else:
                self.record_reference(tag, attribute, value)

    def handle_startendtag(
        self,
        tag: str,
        attrs: list[tuple[str, str | None]],
    ) -> None:
        self.handle_starttag(tag, attrs)


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.passed: list[str] = []
        self.external: set[str] = set()

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warning(self, message: str) -> None:
        self.warnings.append(message)

    def passed_check(self, message: str) -> None:
        self.passed.append(message)


def tracked_html_files() -> list[str]:
    command = [
        "git",
        "-C",
        str(ROOT),
        "ls-files",
        "*.html",
    ]

    result = subprocess.run(
        command,
        check=True,
        capture_output=True,
        text=True,
    )

    return sorted(
        line.strip()
        for line in result.stdout.splitlines()
        if line.strip()
    )


def parse_page(filename: str, report: Report) -> ParsedPage | None:
    path = ROOT / filename

    if not path.is_file():
        report.error(f"{filename}: tracked HTML file is missing")
        return None

    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as error:
        report.error(f"{filename}: invalid UTF-8: {error}")
        return None

    parser = LinkParser(filename)

    try:
        parser.feed(text)
        parser.close()
    except Exception as error:
        report.error(f"{filename}: HTML parsing failed: {error}")
        return None

    duplicates = sorted(
        element_id
        for element_id, count in Counter(parser.ids).items()
        if count > 1
    )

    if duplicates:
        report.error(
            f"{filename}: duplicate IDs: {', '.join(duplicates)}"
        )
    else:
        report.passed_check(f"{filename}: IDs are unique")

    return ParsedPage(
        ids=parser.ids,
        references=parser.references,
    )


def is_external(target: str) -> bool:
    split = urlsplit(target)

    if split.scheme.lower() in EXTERNAL_SCHEMES:
        return True

    return target.startswith("//")


def resolve_local_path(
    source_file: str,
    target: str,
) -> tuple[str | None, str | None]:
    split = urlsplit(target)
    raw_path = unquote(split.path)
    fragment = split.fragment or None

    # An empty path means an anchor on the current page.
    if raw_path == "":
        return source_file, fragment

    if raw_path.startswith("/"):
        relative = posixpath.normpath(raw_path.lstrip("/"))
    else:
        source_directory = posixpath.dirname(source_file)
        relative = posixpath.normpath(
            posixpath.join(source_directory, raw_path)
        )

    # Do not allow references outside the repository.
    if relative == ".." or relative.startswith("../"):
        return None, fragment

    candidate = ROOT / relative

    # Directory links resolve to that directory's index page.
    if candidate.is_dir():
        relative = posixpath.join(relative, "index.html")
        candidate = ROOT / relative

    # Support extensionless links when an equivalent HTML file exists.
    if not candidate.exists() and not Path(relative).suffix:
        html_relative = f"{relative}.html"
        html_candidate = ROOT / html_relative

        if html_candidate.exists():
            relative = html_relative

    return relative, fragment

def validate_reference(
    reference: Reference,
    pages: dict[str, ParsedPage],
    report: Report,
) -> None:
    target = reference.target
    location = (
        f"{reference.source_file}:{reference.line} "
        f"<{reference.tag} {reference.attribute}>"
    )

    if not target:
        report.error(f"{location}: empty destination")
        return

    if target == "#":
        report.warning(f"{location}: placeholder destination #")
        return

    if is_external(target):
        report.external.add(target)
        return

    resolved, fragment = resolve_local_path(
        reference.source_file,
        target,
    )

    if resolved is None:
        report.error(
            f"{location}: destination escapes repository: {target}"
        )
        return

    candidate = ROOT / resolved

    if not candidate.exists():
        report.error(
            f"{location}: missing local destination: "
            f"{target} -> {resolved}"
        )
        return

    if fragment:
        fragment = unquote(fragment)

        if resolved not in pages:
            if candidate.suffix.lower() == ".html":
                report.error(
                    f"{location}: cannot validate anchor "
                    f"#{fragment} because {resolved} was not parsed"
                )
            return

        available_ids = set(pages[resolved].ids)

        if fragment not in available_ids:
            report.error(
                f"{location}: missing anchor #{fragment} "
                f"in {resolved}"
            )


def main() -> int:
    report = Report()

    try:
        html_files = tracked_html_files()
    except subprocess.CalledProcessError as error:
        print(f"Could not list tracked HTML files: {error}")
        return 2

    if not html_files:
        print("No tracked HTML files found.")
        return 2

    pages: dict[str, ParsedPage] = {}

    for filename in html_files:
        parsed = parse_page(filename, report)

        if parsed is not None:
            pages[filename] = parsed

    references_checked = 0

    for page in pages.values():
        for reference in page.references:
            references_checked += 1
            validate_reference(reference, pages, report)

    print("Full Internal Link Validation")
    print("=============================")
    print(f"Tracked HTML files: {len(html_files)}")
    print(f"Parsed HTML files: {len(pages)}")
    print(f"References checked: {references_checked}")
    print(f"External destinations found: {len(report.external)}")
    print()

    if report.errors:
        print(f"ERRORS ({len(report.errors)})")
        for error in report.errors:
            print(f"  [ERROR] {error}")
        print()

    if report.warnings:
        print(f"WARNINGS ({len(report.warnings)})")
        for warning in report.warnings:
            print(f"  [WARN] {warning}")
        print()

    print(f"PASSED CHECKS ({len(report.passed)})")
    for passed in report.passed:
        print(f"  [PASS] {passed}")

    print()
    print("External HTTP/HTTPS links were recorded but not contacted.")

    if report.errors:
        print("RESULT: FAILED")
        return 1

    print("RESULT: PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
