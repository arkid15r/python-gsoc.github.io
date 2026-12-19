"""Pelican plugin: small pages at old addresses that send visitors to the new ones.

Addresses come from the REDIRECTS setting, e.g. {"AI.html": "ai.html"}. Each old
address gets a page that redirects at once, without JavaScript.

URLs are case-sensitive, and so is GitHub Pages, where the site is built and
published. macOS disks usually are not: there "AI.html" and "ai.html" are one
file, and writing the redirect would replace the page it points to. On such a
disk a redirect that differs from its target only in letter case is skipped.
"""

import logging
import os
from html import escape
from pathlib import Path, PurePosixPath

from pelican import signals

log = logging.getLogger(__name__)

PAGE = """<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <title>Page moved</title>
    <link rel="canonical" href="{url}">
    <meta http-equiv="refresh" content="0; url={url}">
  </head>
  <body>
    <p>This page has moved to <a href="{url}">{url}</a>.</p>
  </body>
</html>
"""


def is_case_sensitive(directory: Path) -> bool:
    """Whether files in ``directory`` whose names differ only in case are different files."""
    probe = directory / ".Redirects-Case-Probe"
    probe.touch()
    try:
        return not (directory / ".redirects-case-probe").exists()
    finally:
        probe.unlink()


def write_redirects(pelican) -> None:
    output = Path(pelican.output_path)
    case_sensitive = is_case_sensitive(output)
    for old, new in pelican.settings.get("REDIRECTS", {}).items():
        if not (output / new).is_file():
            raise ValueError(f"REDIRECTS: {old} points at {new}, which the site does not have")
        if old.lower() == new.lower() and not case_sensitive:
            log.info("Skipped redirect %s -> %s: this disk ignores letter case", old, new)
            continue
        if (output / old).exists():
            raise ValueError(f"REDIRECTS: {old} is still a page of the site; remove the redirect")
        url = os.path.relpath(PurePosixPath(new), PurePosixPath(old).parent)
        (output / old).parent.mkdir(parents=True, exist_ok=True)
        (output / old).write_text(PAGE.format(url=escape(url)), encoding="utf-8")


def register() -> None:
    signals.finalized.connect(write_redirects)
