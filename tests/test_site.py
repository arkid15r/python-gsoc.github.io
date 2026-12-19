"""Checks on the built site: nothing that other sites link to may silently disappear."""

import re

import pytest
from conftest import ROOT, build_site, read_page

import pelicanconf

# Page -> anchors that the menu, other pages, archived years or other sites link to.
PAGES = {
    "index.html": ["gettingstarted", "easybugs", "apply", "bad", "contact"],
    "ai.html": [],
    "application_template.html": [],
    "blogs.html": [],
    "contributors.html": [
        "selectiontips",
        "faq",
        "choosing",
        "knowledge",
        "dearsir",
        "ask2ask",
        "unanswered",
        "slots",
        "previous",
        "meflin",
    ],
    "deadlines.html": [],
    "ideas.html": ["ideas"],
    "mentors.html": ["whatmentor", "sub-orgs", "orgtemplate"],
}
ARCHIVED_YEARS = sorted(
    path.name for path in (ROOT / "content" / "archive").iterdir() if path.is_dir()
)
# GitHub's old Jekyll build made these pages from the .md files beside them.
ARCHIVED_APPLICATION_TEMPLATES = [
    "2018/application2018.html",
    "2019/application2019.html",
    "2022/ApplicationTemplate.html",
    "2023/ApplicationTemplate.html",
    "2024/ApplicationTemplate.html",
]


@pytest.mark.parametrize("name", PAGES)
def test_page_is_published_with_its_anchors(site, name):
    page = read_page(site, name)
    missing = [anchor for anchor in PAGES[name] if anchor not in page.ids]
    assert not missing, f"{name} lost the anchors {missing}; links to them would break"


@pytest.mark.parametrize("name", PAGES)
def test_page_html_is_well_formed(site, name):
    page = read_page(site, name)
    assert not page.unbalanced, f"{name}: {page.unbalanced}"
    duplicates = sorted({anchor for anchor in page.ids if page.ids.count(anchor) > 1})
    assert not duplicates, f"{name} uses the ids {duplicates} more than once"


@pytest.mark.parametrize("name", PAGES)
def test_every_heading_links_to_itself(site, name):
    html = (site / name).read_text(encoding="utf-8")
    main = html[html.index("<main") : html.index("</main>")]
    page = read_page(site, name)
    for heading in re.findall(r"<h[2-4]\b.*?</h[2-4]>", main, re.DOTALL):
        link = re.search(r'class="heading-anchor"\s+href="#([^"]+)"', heading)
        assert link, f"{name}: no link in {heading[:80]}"
        assert link.group(1) in page.ids, f"{name}: #{link.group(1)} goes nowhere"


def test_section_headings_link_to_the_addresses_other_sites_use(site):
    html = (site / "index.html").read_text(encoding="utf-8")
    for anchor in ("gettingstarted", "apply", "contact", "easybugs", "bad"):
        assert f'class="heading-anchor" href="#{anchor}"' in html, anchor


@pytest.mark.parametrize("name", PAGES)
def test_page_has_title_menu_and_footer(site, name):
    html = (site / name).read_text(encoding="utf-8")
    page = read_page(site, name)
    assert re.fullmatch(r"Python GSoC \u2013 .+", page.title.strip()), page.title
    assert html.count('<nav id="menu">') == 1
    assert html.count('<footer class="site-footer">') == 1
    for _label, link in pelicanconf.MENU:
        assert f"./{link}" in page.links, f"{name}: menu entry {link} is missing"


def test_no_unexpected_pages(site):
    published = {path.name for path in site.glob("*.html")}
    assert published >= {*PAGES, "404.html", "students.html", "ApplicationTemplate.html"}
    assert published - {*PAGES, "404.html", "students.html"} <= set(pelicanconf.REDIRECTS)


def test_menu_points_at_existing_pages_and_anchors(site):
    for label, link in pelicanconf.MENU:
        name, _, anchor = link.partition("#")
        assert (site / name).is_file(), f"menu entry '{label}' points at missing page {name}"
        if anchor:
            assert anchor in read_page(site, name).ids, (
                f"menu entry '{label}': no #{anchor} in {name}"
            )


def test_root_files_are_published(site):
    for name in ("CNAME", "robots.txt", "favicon.ico", "sitemap.xml", "students.html"):
        assert (site / name).is_file(), name
    assert (site / "CNAME").read_text().strip() == "python-gsoc.org"
    assert (site / "logos" / "psf.png").is_file()
    for asset in ("css/site.css", "js/menu.js", "js/shuffle.js"):
        assert (site / "theme" / asset).is_file(), asset


def test_sitemap_lists_every_page(site):
    sitemap = (site / "sitemap.xml").read_text(encoding="utf-8")
    locations = set(re.findall(r"<loc>(.*?)</loc>", sitemap))
    expected = {
        f"{pelicanconf.CANONICAL_URL}/{'' if name == 'index.html' else name}" for name in PAGES
    }
    assert locations == expected


@pytest.mark.parametrize("year", ARCHIVED_YEARS)
def test_archived_year_is_published_and_hidden_from_search_engines(site, year):
    assert (site / year / "index.html").is_file()
    robots = (site / "robots.txt").read_text(encoding="utf-8")
    assert f"Disallow: /{year}/" in robots, f"add 'Disallow: /{year}/' to content/extra/robots.txt"


def test_archived_years_match_the_source_files(site):
    source = ROOT / "content" / "archive"
    for path in source.rglob("*"):
        if path.is_file() and not path.name.startswith("."):
            assert (site / path.relative_to(source)).read_bytes() == path.read_bytes(), path


@pytest.mark.parametrize("address", ARCHIVED_APPLICATION_TEMPLATES)
def test_archived_application_template_is_published(site, address):
    assert (site / address).is_file()
    assert (site / address).with_suffix(".md").is_file()
    assert read_page(site, address).ids, f"{address}: heading anchors are missing"


def test_application_template_keeps_its_github_address():
    """Other projects link to this file on GitHub; it sends them on to the page."""
    pointer = (ROOT / "ApplicationTemplate.md").read_text(encoding="utf-8")
    assert f"{pelicanconf.CANONICAL_URL}/application_template.html" in pointer


def test_ideas_page_without_sub_orgs_has_no_empty_list(site_without_sub_orgs):
    html = (site_without_sub_orgs / "ideas.html").read_text(encoding="utf-8")
    assert 'id="container"' not in html
    assert "shuffle.js" not in html


def test_ideas_page_lists_each_sub_org(site_with_sub_orgs):
    html = (site_with_sub_orgs / "ideas.html").read_text(encoding="utf-8")
    page = read_page(site_with_sub_orgs, "ideas.html")
    assert not page.unbalanced, page.unbalanced
    assert {"container", "sub-org-example-org", "sub-org-minimal-org"} <= set(page.ids)
    assert "C++ &lt;-&gt; Python &amp; R" in html, "sub-org text must be escaped"
    assert html.count('class="sub-org shuffleMe"') == 2
    assert "./logos/psf.png" in page.sources
    for link in (
        "https://example.org/gsoc/ideas",
        "https://example.org/source",
        "https://example.org/chat",
        "mailto:mentors@example.org",
        "https://example.org/minimal/ideas",
    ):
        assert link in page.links, link
    assert html.count("Source Code") == 1, "a sub-org without source_url gets no Source Code link"
    assert re.search(r'class="heading-anchor"\s+href="#sub-org-example-org"', html)
    assert "./theme/js/shuffle.js" in page.sources


def test_archive_build_is_self_contained(tmp_path):
    year = build_site(tmp_path / "2099", GSOC_ARCHIVE_YEAR="2099")
    html = (year / "index.html").read_text(encoding="utf-8")
    assert 'class="archived"' in html
    assert (year / "theme" / "css" / "site.css").is_file()
    assert not (year / "logos").exists(), "archived years share /logos/ with the live site"
    assert not any(path.name.isdigit() for path in year.iterdir()), "archives must not nest"
    assert 'href="./../favicon.ico"' in html
    assert 'class="heading-anchor" href="#apply"' in html, "archives keep the heading links"


def test_not_found_page_works_from_any_folder(site):
    html = (site / "404.html").read_text(encoding="utf-8")
    assert '<base href="/">' in html
    assert "<script>" not in html


@pytest.mark.parametrize(("old", "new"), pelicanconf.REDIRECTS.items())
def test_old_address_redirects(site, old, new):
    page = (site / new).read_text(encoding="utf-8")
    assert "Page moved" not in page, f"{new} was replaced by its own redirect"
    if old.lower() == new.lower() and (site / new.upper()).exists():
        # This disk ignores letter case (macOS): the old address already opens the
        # page, so there is no redirect file to read. CI on Linux checks the redirect.
        return
    html = (site / old).read_text(encoding="utf-8")
    assert f'http-equiv="refresh" content="0; url={new}"' in html
    assert "Page moved" in html
