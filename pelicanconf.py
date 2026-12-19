"""Pelican settings for python-gsoc.org. Run `uv run just` to see how to build it."""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from sub_orgs import SUB_ORGS_DIR, load_sub_orgs  # noqa: E402

CONTENT = ROOT / "content"


def _publish_at_root(*directories: str) -> dict[str, dict[str, str]]:
    """Publish every file in content/<directory>/ at the same path below the site root."""
    return {
        str(path.relative_to(CONTENT)): {"path": path.relative_to(CONTENT / directory).as_posix()}
        for directory in directories
        for path in (CONTENT / directory).rglob("*")
        if path.is_file()
    }


# Site

# Used where a full address is required, such as the sitemap.
CANONICAL_URL = "https://python-gsoc.org"
DEFAULT_LANG = "en"
GOOGLE_SITE_VERIFICATION = "EVShtJLdVKN58OupOAYPkH6QRA3i-J8q4ZEklgFiZhE"
# Relative links keep the site working on python-gsoc.org, on a fork's GitHub
# Pages address and when opened from disk.
RELATIVE_URLS = True
REPOSITORY_URL = "https://github.com/python-gsoc/python-gsoc.github.io"
SITENAME = "Python GSoC"
SITEURL = ""
SITE_DESCRIPTION = "Python's Google Summer of Code Page"
TIMEZONE = "UTC"

# Content

# The site has no blog. Pointing articles at a folder that does not exist keeps
# Pelican from reading the archived .md files as blog posts.
ARTICLE_PATHS = ["articles"]
# archive/ holds previous years' sites; extra/ holds CNAME, robots.txt, favicon.ico.
EXTRA_PATH_METADATA = _publish_at_root("archive", "extra")
MARKDOWN = {
    "extension_configs": {
        "markdown.extensions.extra": {},
        "markdown.extensions.sane_lists": {},
    },
    "output_format": "html5",
}
PAGE_PATHS = ["pages"]
PAGE_SAVE_AS = "{slug}.html"
PAGE_URL = "{slug}.html"
PATH = "content"
STATIC_PATHS = ["archive", "extra", "logos"]

# Output: pages, the sitemap and the "page not found" page only

ARCHIVES_SAVE_AS = ""
AUTHORS_SAVE_AS = ""
AUTHOR_FEED_ATOM = None
AUTHOR_FEED_RSS = None
AUTHOR_SAVE_AS = ""
CATEGORIES_SAVE_AS = ""
CATEGORY_FEED_ATOM = None
CATEGORY_SAVE_AS = ""
DELETE_OUTPUT_DIRECTORY = True
DIRECT_TEMPLATES = ["404", "sitemap"]
FEED_ALL_ATOM = None
OUTPUT_PATH = "output"
SITEMAP_SAVE_AS = "sitemap.xml"
TAGS_SAVE_AS = ""
TAG_SAVE_AS = ""
TRANSLATION_FEED_ATOM = None

# Theme

# autoescape: text from data files is escaped. Page bodies are HTML already and
# are marked |safe in the templates.
JINJA_ENVIRONMENT = {
    "autoescape": True,
    "keep_trailing_newline": True,
    "lstrip_blocks": True,
    "trim_blocks": True,
}
THEME = "theme"

# Plugins

PLUGINS = ["heading_anchors", "redirects"]
PLUGIN_PATHS = ["plugins"]
# Old address -> new address of renamed pages (see plugins/redirects.py).
REDIRECTS = {
    "AI.html": "ai.html",
    "ApplicationTemplate.html": "application_template.html",
}

# Template data

# Side menu entries as (label, link), in the order they are shown.
MENU = (
    ("Getting Started", "index.html#gettingstarted"),
    ("AI Policy", "ai.html"),
    ("Contributors", "contributors.html"),
    ("Mentors", "mentors.html"),
    ("Project Ideas", "ideas.html"),
    ("Deadlines", "deadlines.html"),
    ("FAQ", "contributors.html#faq"),
    ("Info for Sub-orgs", "mentors.html#sub-orgs"),
    ("Contact", "index.html#contact"),
)
# Cards on the Project Ideas page, validated on load. The tests point
# GSOC_SUB_ORGS_DIR at sample data.
SUB_ORGS = load_sub_orgs(Path(os.environ.get("GSOC_SUB_ORGS_DIR", SUB_ORGS_DIR)))

# Archived years

# `uv run just archive <year>` sets GSOC_ARCHIVE_YEAR to build a frozen copy of the
# current pages into content/archive/<year>/. The copy shows an "Archived" banner
# and takes logos and the favicon from the live site one folder up.
ARCHIVE_YEAR = os.environ.get("GSOC_ARCHIVE_YEAR", "")
SHARED_FILES_URL = "../" if ARCHIVE_YEAR else ""
if ARCHIVE_YEAR:
    DELETE_OUTPUT_DIRECTORY = False
    DIRECT_TEMPLATES = []
    PLUGINS = ["heading_anchors"]
    STATIC_PATHS = []
