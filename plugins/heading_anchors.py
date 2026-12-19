"""Pelican plugin: a "#" link on every heading of a page, to copy a link to it.

Headings h2 to h4 get a link to themselves. The address reuses what other sites
already link to:

- a heading that opens a <section id="..."> links to the section's id;
- a heading with an id of its own keeps it;
- any other heading gets an id made from its text, unique on the page.
"""

import re
from html import unescape

from pelican import signals
from pelican.contents import Page

TAGS = re.compile(r"<section\b[^>]*>|<(h[2-4])\b([^>]*)>(.*?)</\1>", re.DOTALL)
ID = re.compile(r'(?:^|\s)id="([^"]*)"')
# Ids of the page layout around the content (see theme/templates/).
LAYOUT_IDS = {"container", "layout", "main", "menu", "menuLink"}
LINK = '<a class="heading-anchor" href="#{id}" aria-label="Link to this section">#</a>'


def slugify(html: str) -> str:
    text = unescape(re.sub(r"<[^>]+>", "", html)).lower()
    text = re.sub(r"['\u2019]", "", text)  # "don't" -> "dont"
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-") or "section"


def add_heading_anchors(html: str) -> str:
    taken = set(ID.findall(html)) | LAYOUT_IDS
    section_id = None  # id of a section whose first heading is still to come

    def link(match: re.Match) -> str:
        nonlocal section_id
        tag, attributes, text = match.groups()
        if tag is None:  # a <section> tag
            found = ID.search(match.group(0))
            section_id = found.group(1) if found else None
            return match.group(0)
        if own := ID.search(attributes):
            target = own.group(1)
        elif section_id:
            target = section_id
        else:
            base = target = slugify(text)
            number = 2
            while target in taken:
                target = f"{base}-{number}"
                number += 1
            taken.add(target)
            attributes += f' id="{target}"'
        section_id = None
        return f"<{tag}{attributes}>{text}{LINK.format(id=target)}</{tag}>"

    return TAGS.sub(link, html)


def process(content) -> None:
    if isinstance(content, Page) and content._content:
        content._content = add_heading_anchors(content._content)


def register() -> None:
    signals.content_object_init.connect(process)
