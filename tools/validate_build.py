#!/usr/bin/env python3

"""
Read-only build validation for the Not Normal Style static site.

Checks:
- Required deployment files
- CNAME format
- robots.txt and sitemap reference
- XML validity
- Sitemap URLs and matching local pages
- Web manifest JSON and referenced icons
- UTF-8 readability
- Empty tracked files
- Tracked files that are missing locally
- Accidental environment files or obvious credential filenames
- Existing bilingual and link validators

This script never modifies project files.
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
EXPECTED_HOST = "notnormalstyle.com"
EXPECTED_ORIGIN = f"https://{EXPECTED_HOST}"

REQUIRED_FILES = (
    "index.html",
    "404.html",
    "CNAME",
    "robots.txt",
    "sitemap.xml",
    "site.webmanifest",
    "css/styles.css",
    "js/main.js",
)

VALIDATORS = (
    "tools/audit_bilingual_site.py",
    "tools/validate_links.py",
    "tools/validate_hreflang.py",
    "tools/audit_accessibility.py",
)

DANGEROUS_TRACKED_NAMES = {
    ".env",
    "id_rsa",
    "id_ed25519",
    "credentials.json",
    "service-account.json",
}

SITEMAP_NAMESPACE = {
    "sm": "http://www.sitemaps.org/schemas/sitemap/0.9"
}


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.passes: list[str] = []

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warning(self, message: str) -> None:
        self.warnings.append(message)

    def passed(self, message: str) -> None:
        self.passes.append(message)


def git_files() -> list[str]:
    result = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files"],
        check=True,
        capture_output=True,
        text=True,
    )

    return sorted(
        line.strip()
        for line in result.stdout.splitlines()
        if line.strip()
    )


def run_validator(filename: str, report: Report) -> None:
    path = ROOT / filename

    if not path.is_file():
        report.error(f"{filename}: validator is missing")
        return

    result = subprocess.run(
        [sys.executable, str(path)],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )

    if result.returncode == 0:
        report.passed(f"{filename}: passed")
        return

    output = "\n".join(
        part.strip()
        for part in (result.stdout, result.stderr)
        if part.strip()
    )

    report.error(
        f"{filename}: failed with exit code {result.returncode}"
    )

    if output:
        for line in output.splitlines():
            if "[ERROR]" in line or "Traceback" in line:
                report.error(f"{filename}: {line.strip()}")


def check_required_files(report: Report) -> None:
    for filename in REQUIRED_FILES:
        path = ROOT / filename

        if not path.is_file():
            report.error(f"{filename}: required file is missing")
        elif path.stat().st_size == 0:
            report.error(f"{filename}: required file is empty")
        else:
            report.passed(f"{filename}: required file exists")


def check_tracked_files(
    tracked: list[str],
    report: Report,
) -> None:
    for filename in tracked:
        path = ROOT / filename

        if not path.exists():
            report.error(f"{filename}: tracked file is missing locally")
            continue

        if path.is_file() and path.stat().st_size == 0:
            report.warning(f"{filename}: tracked file is empty")

        basename = path.name.lower()

        if basename in DANGEROUS_TRACKED_NAMES:
            report.error(
                f"{filename}: sensitive-looking file is tracked"
            )

    report.passed(
        f"Git inventory inspected: {len(tracked)} tracked files"
    )


def check_utf8(tracked: list[str], report: Report) -> None:
    text_suffixes = {
        ".css",
        ".html",
        ".js",
        ".json",
        ".md",
        ".py",
        ".txt",
        ".xml",
        ".yml",
        ".yaml",
    }

    text_names = {
        "CNAME",
        "robots.txt",
        "site.webmanifest",
    }

    checked = 0

    for filename in tracked:
        path = ROOT / filename

        if not path.is_file():
            continue

        if path.suffix.lower() not in text_suffixes and path.name not in text_names:
            continue

        try:
            path.read_text(encoding="utf-8")
        except UnicodeDecodeError as error:
            report.error(f"{filename}: invalid UTF-8: {error}")
        else:
            checked += 1

    report.passed(f"UTF-8 files read successfully: {checked}")


def check_cname(report: Report) -> None:
    path = ROOT / "CNAME"

    if not path.is_file():
        return

    value = path.read_text(encoding="utf-8").strip()

    if value != EXPECTED_HOST:
        report.error(
            f"CNAME: expected {EXPECTED_HOST}, found {value!r}"
        )
    else:
        report.passed(f"CNAME: {EXPECTED_HOST}")


def check_robots(report: Report) -> None:
    path = ROOT / "robots.txt"

    if not path.is_file():
        return

    text = path.read_text(encoding="utf-8")
    expected = f"Sitemap: {EXPECTED_ORIGIN}/sitemap.xml"

    if not re.search(r"(?im)^User-agent:\s*\*$", text):
        report.error("robots.txt: missing User-agent: *")

    if expected not in text:
        report.error(
            f"robots.txt: missing expected sitemap directive: {expected}"
        )
    else:
        report.passed("robots.txt: sitemap directive is correct")


def local_page_from_url(url: str) -> str | None:
    split = urlsplit(url)

    if split.scheme != "https" or split.netloc != EXPECTED_HOST:
        return None

    path = unquote(split.path)

    if path in {"", "/"}:
        return "index.html"

    relative = path.lstrip("/")

    if relative.endswith("/"):
        relative += "index.html"

    return relative


def check_sitemap(report: Report) -> None:
    path = ROOT / "sitemap.xml"

    if not path.is_file():
        return

    try:
        tree = ET.parse(path)
    except ET.ParseError as error:
        report.error(f"sitemap.xml: invalid XML: {error}")
        return

    root = tree.getroot()

    expected_root = (
        "{http://www.sitemaps.org/schemas/sitemap/0.9}urlset"
    )

    if root.tag != expected_root:
        report.error(
            f"sitemap.xml: unexpected root element {root.tag!r}"
        )
        return

    locations = [
        element.text.strip()
        for element in root.findall("sm:url/sm:loc", SITEMAP_NAMESPACE)
        if element.text and element.text.strip()
    ]

    if not locations:
        report.error("sitemap.xml: contains no <loc> entries")
        return

    duplicates = sorted(
        location
        for location in set(locations)
        if locations.count(location) > 1
    )

    for duplicate in duplicates:
        report.error(f"sitemap.xml: duplicate URL {duplicate}")

    for location in locations:
        local_page = local_page_from_url(location)

        if local_page is None:
            report.error(
                f"sitemap.xml: URL is outside expected HTTPS origin: "
                f"{location}"
            )
            continue

        if not (ROOT / local_page).is_file():
            report.error(
                f"sitemap.xml: URL has no matching local page: "
                f"{location} -> {local_page}"
            )

    lastmods = [
        element.text.strip()
        for element in root.findall(
            "sm:url/sm:lastmod",
            SITEMAP_NAMESPACE,
        )
        if element.text and element.text.strip()
    ]

    for value in lastmods:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            report.error(
                f"sitemap.xml: invalid lastmod format {value!r}"
            )

    portuguese_public_pages = sorted(
        path.relative_to(ROOT).as_posix()
        for path in (ROOT / "pt").glob("*.html")
        if path.name not in {"obrigado.html"}
    )

    sitemap_local_pages = {
        local_page_from_url(location)
        for location in locations
    }

    missing_portuguese = [
        filename
        for filename in portuguese_public_pages
        if filename not in sitemap_local_pages
    ]

    if missing_portuguese:
        report.warning(
            "sitemap.xml: Portuguese public pages are not yet listed: "
            + ", ".join(missing_portuguese)
        )

    report.passed(
        f"sitemap.xml: valid XML with {len(locations)} URLs"
    )


def manifest_local_path(target: str) -> Path | None:
    split = urlsplit(target)

    if split.scheme or split.netloc:
        return None

    path = unquote(split.path).lstrip("/")

    if not path:
        return None

    return ROOT / path


def check_manifest(report: Report) -> None:
    path = ROOT / "site.webmanifest"

    if not path.is_file():
        return

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        report.error(f"site.webmanifest: invalid JSON: {error}")
        return

    for key in ("name", "short_name", "icons"):
        if key not in data:
            report.error(
                f"site.webmanifest: missing required project field {key!r}"
            )

    icons = data.get("icons")

    if not isinstance(icons, list) or not icons:
        report.error("site.webmanifest: icons must be a non-empty list")
        return

    for index, icon in enumerate(icons, start=1):
        if not isinstance(icon, dict):
            report.error(
                f"site.webmanifest: icon {index} is not an object"
            )
            continue

        source = icon.get("src")

        if not isinstance(source, str) or not source.strip():
            report.error(
                f"site.webmanifest: icon {index} has no valid src"
            )
            continue

        local_path = manifest_local_path(source)

        if local_path is not None and not local_path.is_file():
            report.error(
                f"site.webmanifest: missing icon {source}"
            )

    report.passed("site.webmanifest: valid JSON")


def main() -> int:
    report = Report()

    try:
        tracked = git_files()
    except subprocess.CalledProcessError as error:
        print(f"Could not inspect Git files: {error}")
        return 2

    check_required_files(report)
    check_tracked_files(tracked, report)
    check_utf8(tracked, report)
    check_cname(report)
    check_robots(report)
    check_sitemap(report)
    check_manifest(report)

    for validator in VALIDATORS:
        run_validator(validator, report)

    print("Complete Build Validation")
    print("=========================")
    print(f"Tracked files: {len(tracked)}")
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

    if report.errors:
        print("RESULT: FAILED")
        return 1

    print("RESULT: PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
