"""The "#" link added to headings by plugins/heading_anchors.py."""

import re

from heading_anchors import add_heading_anchors


def anchors(html: str) -> list[str]:
    return re.findall(r'class="heading-anchor" href="#([^"]*)"', add_heading_anchors(html))


def test_heading_opening_a_section_links_to_the_section():
    html = '<section id="apply"><h2>How to apply</h2><h3>Tip</h3></section>'
    assert anchors(html) == ["apply", "tip"]


def test_heading_keeps_its_own_id():
    assert anchors('<section id="apply"><h3 id="bad">Bad</h3></section>') == ["bad"]


def test_new_ids_are_unique_and_avoid_existing_ones():
    html = '<h3>Project name</h3><h3>Project name</h3><p id="project-name-2"></p><h4>Main</h4>'
    result = add_heading_anchors(html)
    assert re.findall(r'<h[34] id="([^"]*)"', result) == [
        "project-name",
        "project-name-3",
        "main-2",
    ]


def test_id_is_made_from_the_text_only():
    html = "<h3><i class=\"fa fa-star\"></i> Don't &amp; won't!</h3>"
    assert anchors(html) == ["dont-wont"]


def test_h1_and_h5_are_left_alone():
    html = "<h1>Title</h1><h5>Small</h5>"
    assert add_heading_anchors(html) == html
