# Maintaining python-gsoc.org

For the Python org admins who run the site. The [README](README.md#contributing)
covers what contributors do; this guide covers the rest.

## Set up

Install [git](https://git-scm.com) and
[uv](https://docs.astral.sh/uv/getting-started/installation/), then clone the
repository itself (with write access there is no need for a fork):

```sh
git clone https://github.com/python-gsoc/python-gsoc.github.io.git
cd python-gsoc.github.io
uv run just install
```

Every tool, the `just` task runner and the lychee link checker included, comes
from `.venv/`, which is why commands start with `uv run`. Run `uv run just` on
its own to list every task.

Tip: to type `just <task>` without `uv run`, either activate the environment
(`source .venv/bin/activate`) or install `just` once for your user with
`uv tool install rust-just`.

If `uv run just install` stops with "Cowardly refusing to install hooks with
`core.hooksPath` set", your git config points all repositories at one hooks
folder. Give this repository its own instead:

```sh
git config --local core.hooksPath .git/hooks
GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath GIT_CONFIG_VALUE_0= uv run pre-commit install
```

## How the site works

The site is built with [Pelican](https://getpelican.com), a static site
generator written in Python. Pages are written in Markdown; the menu, header and
footer live in one place and are added to every page when the site is built.

| What                               | Where                                   |
| ---------------------------------- | --------------------------------------- |
| Page text                          | `content/pages/*.md`                    |
| Menu entries                       | `MENU` in `pelicanconf.py`              |
| Sub-orgs on the Project Ideas page | `data/sub_orgs/*.yaml`                  |
| Sub-org file rules                 | `sub_orgs.py`                           |
| Logos                              | `content/logos/`                        |
| Files copied to the site root      | `content/extra/` (CNAME, robots.txt, …) |
| Previous years (frozen copies)     | `content/archive/<year>/`               |
| Redirects from old addresses       | `REDIRECTS` in `pelicanconf.py`         |
| "#" links on headings              | `plugins/heading_anchors.py`            |
| Page layout, menu, footer          | `theme/templates/`                      |
| Styles and scripts                 | `theme/static/`                         |
| Tests                              | `tests/`                                |
| Tasks (`uv run just ...`)          | `justfile`                              |

`LICENSE.md` and `ApplicationTemplate.md` stay at the top of the repository
because the site and other projects link to them there. `ApplicationTemplate.md`
only points to the page; the template text is in
`content/pages/application_template.md`.

## Reviewing pull requests

- CI must pass. It runs `uv run just lint`, `uv run just test` and `uv run just linkcheck`.
- For a new sub-org, check that it has been accepted for this year, and look at
  its card: the logo is readable and the links lead to the right places.
- To try a pull request locally, check it out with the
  [GitHub CLI](https://cli.github.com), `gh pr checkout <number>`, or with git
  alone, `git fetch origin pull/<number>/head:pr-<number>` and
  `git switch pr-<number>`. Then run `uv run just serve`.
- Merging to `main` publishes the site (see [Publishing](#publishing)).

## Edit a page

Edit the Markdown file in `content/pages/`. A page is a stack of sections:

```markdown
<section id="apply" class="ribbon" markdown="1">

## How to apply

Text, lists and links in ordinary Markdown.

</section>
```

- `id` is the address other pages link to (`index.html#apply`). Do not rename
  or remove an existing one: other sites link to them, and the tests fail if one
  disappears.
- `class="ribbon"` gives the section the dark background; leave it out for a
  white one.
- `markdown="1"` is required for the Markdown inside the section to be rendered.
- Every heading (`##` to `####`) gets a "#" link to itself when the site is
  built. The first heading of a section links to the section's `id`; other
  headings get an id made from their text, so renaming such a heading changes
  its address.
- Indent nested lists by four spaces.

`uv run just serve` rebuilds the site whenever a page, template, style or
`pelicanconf.py` is saved; reload the browser to see the change. Sub-org files
in `data/sub_orgs/` are the exception: after changing one, press Ctrl+C and run
`uv run just serve` again.

## Add or rename a page

Create `content/pages/<name>.md` starting with:

```markdown
---
Title: Page title
Slug: name
---
```

It is published as `/<name>.html`. Add it to `MENU` in `pelicanconf.py` if it
should appear in the menu, and to `PAGES` in `tests/test_site.py`, with the
anchors other sites link to.

Page addresses are case-sensitive. When a page is renamed, add the old address
to `REDIRECTS` in `pelicanconf.py` so old links still reach it; the build then
writes a small page at the old address that forwards to the new one.

## Checks and automation

| Command                          | What it checks                                                                         |
| -------------------------------- | -------------------------------------------------------------------------------------- |
| `uv run just check`              | All of the next three: what CI runs on a pull request                                  |
| `uv run just lint`               | Python, templates, Markdown, YAML, GitHub workflows and spelling (also runs on commit) |
| `uv run just test`               | Pages, anchors, menu, archives and sub-org files are all in place                      |
| `uv run just linkcheck`          | Every link, anchor and image inside the site, archives included                        |
| `uv run just linkcheck-external` | Links from the current pages to other websites                                         |
| `uv run just ruff`               | Python files only: lint and format with ruff, fixing what it can                       |

The workflows in `.github/workflows/`:

| Workflow     | When                            | What                                                                    |
| ------------ | ------------------------------- | ----------------------------------------------------------------------- |
| `ci.yml`     | pull requests, pushes to `main` | the checks of `uv run just check`                                       |
| `deploy.yml` | every push to `main`            | builds the site and publishes it                                        |
| `links.yml`  | Mondays, or run it by hand      | checks links to other websites; opens or updates a `broken-links` issue |

Every dependency is pinned to an exact version: Python packages in
`pyproject.toml` and `uv.lock`, pre-commit hooks and GitHub Actions to commit
SHAs. Dependabot (`.github/dependabot.yml`) opens a weekly pull request when any
of them has a new version; merge it once CI passes. Two pins are updated by
hand: the Python version (`requires-python` in `pyproject.toml`, also
`target-version` under `[tool.ruff]`) and the uv version (`version:` of the
setup-uv steps in `.github/workflows/`).

When `links.yml` opens or updates the `broken-links` issue, run
`uv run just linkcheck-external` to see the same list locally. Fix or remove each
link (in `content/pages/`, or the sub-org's file in `data/sub_orgs/`), then
close the issue once the fix is merged. If a link is still broken the next
Monday, a new issue is opened.

Archived years are checked for links *inside* the site only. Their links to
other websites are left as they were, even where the destination is gone.

## Publishing

Merging to `main` runs `.github/workflows/deploy.yml`, which builds the site and
publishes it to GitHub Pages. To publish again without a change, run the Deploy
workflow from the Actions tab.

This needs the repository setting **Settings → Pages → Source** to be **GitHub
Actions**. Set it before the first deployment: while it still says "Deploy from
a branch", GitHub publishes the repository files as they are, and the site
breaks.

## Starting a new year

1. Freeze the finished year: `uv run just archive 2027`. This builds the current
   pages into `content/archive/2027/` with an "Archived" banner, and adds
   `Disallow: /2027/` to `content/extra/robots.txt` so search engines skip it.
2. Run `uv run just check`. A link that worked on the live pages but not inside the
   archive folder is reported here; fix it in the archived HTML. Expect one
   every year: the home page links to last year's ideas page as
   `2026/ideas.html`, which inside `content/archive/2027/index.html` must become
   `../2026/ideas.html`.
3. Update the live pages for the new year: search `content/pages/` for the old
   year, reset `deadlines.md`, and delete the `*.yaml` files in
   `data/sub_orgs/` (keep its `README.md`).
