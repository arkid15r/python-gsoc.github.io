# Tasks for the python-gsoc.org site. Run `uv run just` to list them.

# pipefail: a failed link check still fails after its output is filtered.
set shell := ["bash", "-euo", "pipefail", "-c"]

# --remap and --root-dir point links to python-gsoc.org and links starting with
# "/" at the local build. The GitHub workflows run these same tasks.
lychee := 'uv run lychee --config lychee.toml --remap "^https?://(www\.)?python-gsoc\.org/?(.*)\$ file://' + site + '/\$2" --root-dir "' + site + '"'

# lychee has no option to leave the emoji out of its summary.
no_emoji := 'perl -CSD -pe "s/[\x{2300}-\x{23FF}\x{2600}-\x{27BF}\x{1F000}-\x{1FAFF}]\x{FE0F}? ?//g"'
output := "output"
site := justfile_directory() / output

[private]
default:
    @{{ just_executable() }} --list

# Freeze the current pages as an archived year: uv run just archive 2027
[group("archive")]
archive year: && (hide-from-search-engines year)
    @case "{{ year }}" in 20[0-9][0-9]) ;; *) echo "Usage: uv run just archive 2027"; exit 1 ;; esac
    @test ! -e "content/archive/{{ year }}" || { echo "content/archive/{{ year }} already exists"; exit 1; }
    GSOC_ARCHIVE_YEAR={{ year }} uv run pelican --fatal warnings --output "content/archive/{{ year }}"
    @echo "Created content/archive/{{ year }}."

# Add "Disallow: /<year>/" to robots.txt, after the other years
[private]
hide-from-search-engines year:
    #!/usr/bin/env -S uv run --quiet python
    from pathlib import Path

    robots = Path("content/extra/robots.txt")
    rule = "Disallow: /{{ year }}/"
    lines = robots.read_text(encoding="utf-8").splitlines()
    if rule not in lines:
        after = [i for i, line in enumerate(lines) if line.startswith(("User-agent:", "Disallow:"))]
        lines.insert(after[-1] + 1, rule)
        robots.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"Added '{rule}' to {robots}.")
    print("Next: run 'uv run just check'.")

# Build the site into output/
[group("build")]
build:
    uv run pelican --fatal warnings

# Remove build output and caches
[group("build")]
clean:
    rm -rf "{{ output }}" .pytest_cache .ruff_cache

# Preview at http://localhost:11111, rebuilding on every change
[group("build")]
serve:
    uv run pelican --autoreload --listen --port 11111

alias run := serve

# Run everything CI runs on a pull request
[group("check")]
check: lint test linkcheck

# Run all code quality checks (the pre-commit hooks)
[group("check")]
lint:
    uv run pre-commit run --all-files --show-diff-on-failure

# Check links, anchors and images inside the site
[group("check")]
linkcheck: build
    {{ lychee }} --offline '{{ output }}/**/*.html' | {{ no_emoji }}

# Check links to other websites (anchors there are not checked); extra lychee options may follow
[group("check")]
linkcheck-external *options: build
    {{ lychee }} --include-fragments=none {{ options }} '{{ output }}/*.html' | {{ no_emoji }}

# Lint and format the Python files, fixing what can be fixed
[group("check")]
ruff:
    uv run pre-commit run --all-files ruff-check
    uv run pre-commit run --all-files ruff-format

# Run the tests
[group("check")]
test:
    uv run pytest

# Create .venv/, install dependencies and the git pre-commit hook
[group("setup")]
install: venv
    uv sync
    uv run pre-commit install

# Create the virtual environment in .venv/
[group("setup")]
venv:
    uv venv --allow-existing
