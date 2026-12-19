"""Shared fixtures: build the site once per test run and hand out the result."""

import os
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
FIXTURE_SUB_ORGS = ROOT / "tests" / "fixtures" / "sub_orgs"


def build_site(output: Path, **env: str) -> Path:
    """Run Pelican into ``output``, failing on any warning."""
    subprocess.run(
        [sys.executable, "-m", "pelican", "--fatal", "warnings", "--output", str(output)],
        cwd=ROOT,
        env={**os.environ, **env},
        check=True,
        capture_output=True,
        text=True,
    )
    return output


@pytest.fixture(scope="session")
def site(tmp_path_factory) -> Path:
    """The site as it is published, built from the real content and data."""
    return build_site(tmp_path_factory.mktemp("site"))


@pytest.fixture(scope="session")
def site_without_sub_orgs(tmp_path_factory) -> Path:
    """The site built before any sub-org is announced: an empty sub-orgs folder."""
    empty = tmp_path_factory.mktemp("no_sub_orgs_data")
    return build_site(tmp_path_factory.mktemp("no_sub_orgs"), GSOC_SUB_ORGS_DIR=str(empty))


@pytest.fixture(scope="session")
def site_with_sub_orgs(tmp_path_factory) -> Path:
    """The site built with the sample sub-orgs from tests/fixtures/sub_orgs/."""
    return build_site(tmp_path_factory.mktemp("sub_orgs"), GSOC_SUB_ORGS_DIR=str(FIXTURE_SUB_ORGS))


class Page(HTMLParser):
    """Just enough HTML parsing for the tests: ids, links and tag balance."""

    VOID = frozenset({"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta"})

    def __init__(self, html: str):
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.links: list[str] = []
        self.sources: list[str] = []
        self.unbalanced: list[str] = []
        self.title = ""
        self._open: list[str] = []
        self.feed(html)
        self.close()
        self.unbalanced += [f"<{tag}> is never closed" for tag in self._open]

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if attributes.get("id"):
            self.ids.append(attributes["id"])
        if tag == "a" and attributes.get("href") is not None:
            self.links.append(attributes["href"])
        if attributes.get("src") is not None:
            self.sources.append(attributes["src"])
        if tag not in self.VOID:
            self._open.append(tag)

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if self._open and self._open[-1] == tag:
            self._open.pop()
        else:
            line, _ = self.getpos()
            self.unbalanced.append(f"line {line}: </{tag}> does not match an open tag")

    def handle_data(self, data):
        if self._open and self._open[-1] == "title":
            self.title += data


def read_page(directory: Path, name: str) -> Page:
    return Page((directory / name).read_text(encoding="utf-8"))
