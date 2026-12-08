#!/usr/bin/env python3

"""
Read-only structural accessibility audit for Not Normal Style.

This checks detectable HTML accessibility issues. It does not replace
manual keyboard, screen-reader, zoom/reflow, motion, and contrast tests.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]

HEADING_TAGS = {"h1", "h2", "h3", "h4", "h5", "h6"}
FORM_CONTROLS = {"input", "select", "textarea"}
LANDMARK_TAGS = {"main", "nav", "header", "footer", "aside"}


@dataclass
class Element:
    tag: str
    attrs: dict[str, str]
    line: int
    text_parts: list[str] = field(default_factory=list)

    @property
    def text(self) -> str:
        return " ".join(
            part.strip()
            for part in self.text_parts
            if part.strip()
        ).strip()


class AccessibilityParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)

        self.stack: list[Element] = []
        self.elements: list[Element] = []
        self.html_lang = ""
        self.title_parts: list[str] = []
        self.in_title = False

        self.ids: list[str] = []
        self.headings: list[Element] = []
        self.images: list[Element] = []
        self.links: list[Element] = []
        self.buttons: list[Element] = []
        self.controls: list[Element] = []
        self.labels: list[Element] = []
        self.iframes: list[Element] = []
        self.media: list[Element] = []
        self.landmarks: list[Element] = []
        self.viewport_contents: list[str] = []
        self.aria_references: list[tuple[str, str, int]] = []

    @staticmethod
    def attrs_dict(
        attrs: list[tuple[str, str | None]],
    ) -> dict[str, str]:
        return {
            key: value if value is not None else ""
            for key, value in attrs
        }

    def classify(self, element: Element) -> None:
        tag = element.tag
        data = element.attrs

        element_id = data.get("id")
        if element_id:
            self.ids.append(element_id)

        if tag == "html":
            self.html_lang = data.get("lang", "").strip()

        if tag in HEADING_TAGS:
            self.headings.append(element)

        if tag == "img":
            self.images.append(element)

        if tag == "a":
            self.links.append(element)

        if tag == "button":
            self.buttons.append(element)

        if tag in FORM_CONTROLS:
            input_type = data.get("type", "").lower()

            if not (
                tag == "input"
                and input_type in {"hidden", "submit", "reset", "button", "image"}
            ):
                self.controls.append(element)

        if tag == "label":
            self.labels.append(element)

        if tag == "iframe":
            self.iframes.append(element)

        if tag in {"audio", "video"}:
            self.media.append(element)

        role = data.get("role", "").lower()

        if tag in LANDMARK_TAGS or role in {
            "main",
            "navigation",
            "banner",
            "contentinfo",
            "complementary",
        }:
            self.landmarks.append(element)

        if tag == "meta" and data.get("name", "").lower() == "viewport":
            self.viewport_contents.append(data.get("content", ""))

        for attribute in (
            "aria-labelledby",
            "aria-describedby",
            "aria-controls",
            "aria-owns",
        ):
            value = data.get(attribute, "").strip()

            if value:
                self.aria_references.append(
                    (attribute, value, element.line)
                )

    def handle_starttag(
        self,
        tag: str,
        attrs: list[tuple[str, str | None]],
    ) -> None:
        element = Element(
            tag=tag,
            attrs=self.attrs_dict(attrs),
            line=self.getpos()[0],
        )

        if tag in FORM_CONTROLS and any(
            ancestor.tag == "label"
            for ancestor in self.stack
        ):
            element.attrs["_implicit_label"] = "true"

        if tag in HEADING_TAGS and any(
            "hidden" in ancestor.attrs
            or ancestor.attrs.get("aria-hidden", "").lower() == "true"
            for ancestor in self.stack
        ):
            element.attrs["_hidden_context"] = "true"

        self.elements.append(element)
        self.classify(element)
        self.stack.append(element)

        if tag == "title":
            self.in_title = True

    def handle_startendtag(
        self,
        tag: str,
        attrs: list[tuple[str, str | None]],
    ) -> None:
        element = Element(
            tag=tag,
            attrs=self.attrs_dict(attrs),
            line=self.getpos()[0],
        )

        if tag in FORM_CONTROLS and any(
            ancestor.tag == "label"
            for ancestor in self.stack
        ):
            element.attrs["_implicit_label"] = "true"

        if tag in HEADING_TAGS and any(
            "hidden" in ancestor.attrs
            or ancestor.attrs.get("aria-hidden", "").lower() == "true"
            for ancestor in self.stack
        ):
            element.attrs["_hidden_context"] = "true"

        self.elements.append(element)
        self.classify(element)

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)

        for element in self.stack:
            element.text_parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False

        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                break

    @property
    def title(self) -> str:
        return " ".join(
            part.strip()
            for part in self.title_parts
            if part.strip()
        ).strip()


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.passes: list[str] = []

    def error(self, filename: str, message: str) -> None:
        self.errors.append(f"{filename}: {message}")

    def warning(self, filename: str, message: str) -> None:
        self.warnings.append(f"{filename}: {message}")

    def passed(self, filename: str, message: str) -> None:
        self.passes.append(f"{filename}: {message}")


def tracked_html_files() -> list[str]:
    result = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "*.html"],
        check=True,
        capture_output=True,
        text=True,
    )

    return sorted(
        line.strip()
        for line in result.stdout.splitlines()
        if line.strip()
    )


def parse(filename: str, report: Report) -> AccessibilityParser | None:
    path = ROOT / filename

    if not path.is_file():
        report.error(filename, "tracked HTML file is missing")
        return None

    parser = AccessibilityParser()

    try:
        parser.feed(path.read_text(encoding="utf-8"))
        parser.close()
    except Exception as error:
        report.error(filename, f"could not parse HTML: {error}")
        return None

    return parser


def accessible_name(element: Element) -> str:
    data = element.attrs

    return (
        data.get("aria-label", "").strip()
        or data.get("title", "").strip()
        or data.get("alt", "").strip()
        or element.text
    )


def audit_document(
    filename: str,
    parser: AccessibilityParser,
    report: Report,
) -> None:
    ids = set(parser.ids)

    if not parser.html_lang:
        report.error(filename, '<html> is missing a lang attribute')

    if not parser.title:
        report.error(filename, "page has no non-empty <title>")

    duplicate_ids = sorted(
        element_id
        for element_id, count in Counter(parser.ids).items()
        if count > 1
    )

    if duplicate_ids:
        report.error(
            filename,
            "duplicate IDs: " + ", ".join(duplicate_ids),
        )

    is_redirect = any(
        element.tag == "meta"
        and element.attrs.get("http-equiv", "").lower() == "refresh"
        for element in parser.elements
    )

    main_landmarks = [
        element
        for element in parser.landmarks
        if element.tag == "main"
        or element.attrs.get("role", "").lower() == "main"
    ]

    if not is_redirect and len(main_landmarks) != 1:
        report.error(
            filename,
            f"expected one main landmark, found {len(main_landmarks)}",
        )

    h1s = [
        heading
        for heading in parser.headings
        if heading.tag == "h1"
    ]

    if not is_redirect and len(h1s) != 1:
        report.warning(
            filename,
            f"expected one h1, found {len(h1s)}",
        )

    previous_level: int | None = None

    for heading in parser.headings:
        level = int(heading.tag[1])

        if (
            not heading.text
            and heading.attrs.get("_hidden_context") != "true"
        ):
            report.error(
                filename,
                f"line {heading.line}: empty {heading.tag}",
            )

        if previous_level is not None and level > previous_level + 1:
            report.warning(
                filename,
                f"line {heading.line}: heading level jumps "
                f"from h{previous_level} to h{level}",
            )

        previous_level = level

    for image in parser.images:
        if "alt" not in image.attrs:
            report.error(
                filename,
                f"line {image.line}: image is missing alt",
            )

    for link in parser.links:
        href = link.attrs.get("href", "").strip()

        if not href:
            report.error(
                filename,
                f"line {link.line}: link has no href",
            )

        if not accessible_name(link):
            report.error(
                filename,
                f"line {link.line}: link has no accessible name",
            )

    for button in parser.buttons:
        if not accessible_name(button):
            report.error(
                filename,
                f"line {button.line}: button has no accessible name",
            )

        button_type = button.attrs.get("type", "").lower()

        if not button_type:
            report.warning(
                filename,
                f"line {button.line}: button has no explicit type",
            )

    label_targets = {
        label.attrs.get("for", "").strip()
        for label in parser.labels
        if label.attrs.get("for", "").strip()
    }

    for control in parser.controls:
        data = control.attrs
        control_id = data.get("id", "").strip()
        has_name = bool(
            data.get("aria-label", "").strip()
            or data.get("aria-labelledby", "").strip()
            or data.get("_implicit_label") == "true"
            or (control_id and control_id in label_targets)
        )

        if not has_name:
            report.error(
                filename,
                f"line {control.line}: "
                f"{control.tag} has no associated label",
            )

        if control.tag == "input":
            input_type = data.get("type", "text").lower()

            if input_type in {
                "email",
                "tel",
                "url",
                "password",
            }:
                if not data.get("autocomplete", "").strip():
                    report.warning(
                        filename,
                        f"line {control.line}: "
                        f"{input_type} input has no autocomplete",
                    )

    for label in parser.labels:
        target = label.attrs.get("for", "").strip()

        if target and target not in ids:
            report.error(
                filename,
                f"line {label.line}: label references missing "
                f"id {target!r}",
            )

    for attribute, value, line in parser.aria_references:
        for target in value.split():
            if target not in ids:
                report.error(
                    filename,
                    f"line {line}: {attribute} references missing "
                    f"id {target!r}",
                )

    for element in parser.elements:
        tabindex = element.attrs.get("tabindex", "").strip()

        if tabindex:
            try:
                value = int(tabindex)
            except ValueError:
                report.error(
                    filename,
                    f"line {element.line}: invalid tabindex "
                    f"{tabindex!r}",
                )
            else:
                if value > 0:
                    report.error(
                        filename,
                        f"line {element.line}: positive tabindex "
                        f"{value} disrupts natural focus order",
                    )

    for iframe in parser.iframes:
        if not iframe.attrs.get("title", "").strip():
            report.error(
                filename,
                f"line {iframe.line}: iframe is missing title",
            )

    for media in parser.media:
        if "autoplay" in media.attrs:
            report.warning(
                filename,
                f"line {media.line}: autoplay media requires "
                "manual review",
            )

    for content in parser.viewport_contents:
        compact = content.lower().replace(" ", "")

        if "user-scalable=no" in compact:
            report.error(
                filename,
                "viewport disables user scaling",
            )

        maximum_scale = re.search(
            r"maximum-scale=([0-9.]+)",
            compact,
        )

        if maximum_scale:
            try:
                value = float(maximum_scale.group(1))
            except ValueError:
                value = 10.0

            if value < 2:
                report.error(
                    filename,
                    "viewport restricts zoom below 200%",
                )

    skip_links = [
        link
        for link in parser.links
        if link.attrs.get("href", "").startswith("#")
        and (
            "skip" in link.attrs.get("class", "").lower()
            or "skip" in link.text.lower()
            or "pular" in link.text.lower()
        )
    ]

    if not is_redirect and not skip_links:
        report.warning(
            filename,
            "no skip-to-content link detected",
        )

    report.passed(filename, "structural audit completed")


def main() -> int:
    report = Report()

    try:
        filenames = tracked_html_files()
    except subprocess.CalledProcessError as error:
        print(f"Could not list tracked HTML files: {error}")
        return 2

    parsed_count = 0

    for filename in filenames:
        parser = parse(filename, report)

        if parser is None:
            continue

        parsed_count += 1
        audit_document(filename, parser, report)

    print("Structural Accessibility Audit")
    print("==============================")
    print(f"Tracked HTML files: {len(filenames)}")
    print(f"Parsed HTML files: {parsed_count}")
    print()

    if report.errors:
        print(f"ERRORS ({len(report.errors)})")
        for item in report.errors:
            print(f"  [ERROR] {item}")
        print()

    if report.warnings:
        print(f"WARNINGS ({len(report.warnings)})")
        for item in report.warnings:
            print(f"  [WARN] {item}")
        print()

    print(f"PASSED CHECKS ({len(report.passes)})")
    for item in report.passes:
        print(f"  [PASS] {item}")

    print()
    print(
        "Manual testing is still required for keyboard operation, "
        "focus visibility, contrast, zoom/reflow, reduced motion, "
        "and screen-reader behaviour."
    )

    if report.errors:
        print("RESULT: FAILED")
        return 1

    print("RESULT: PASSED WITH MANUAL REVIEW REQUIRED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
