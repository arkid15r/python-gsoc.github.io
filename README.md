# Python's Google Summer of Code Site

This repository holds the source of <https://python-gsoc.org>: the ideas page,
FAQs, schedules and plans for Python's participation in Google Summer of Code.
The site lives on GitHub so that anyone can improve it with a pull request.

## Students: Read this!

Please read [How to get started with
GSoC](https://python-gsoc.org/index.html#gettingstarted) first!

**This repo is a bad place to look for a first commit during GSoC.** This
website is not a valid GSoC project because there isn't enough code or changes
to employ a student for a few months.  You probably want to look at the issue
trackers for our sub-orgs if you're looking for a good first commit.  [You can
see the list of python sub-orgs here](https://python-gsoc.org/ideas.html) and
each one has their own website, issue tracker, getting started instructions and
so on.  Have fun!

If you're looking between September and February, be aware that the list of
sub-orgs may not be up to date for the next season of GSoC yet, and mentors may
be taking a well-deserved break.

## Contributing

This guide is for sub-org admins who add their sub-org to the [Project
Ideas](https://python-gsoc.org/ideas.html) page or update its entry. The Python
org admins review each pull request; once it is merged the site is updated
within a few minutes.

The rest of the site is kept by the Python org admins. To report a mistake or
suggest a change to it, please [open an
issue](https://github.com/python-gsoc/python-gsoc.github.io/issues).

### Set up a local copy

1. Install [git](https://git-scm.com) and
   [uv](https://docs.astral.sh/uv/getting-started/installation/) (on macOS:
   `brew install uv`). Nothing else: uv puts Python and every other tool the
   site needs into the project's `.venv/` folder. On Windows, run the commands
   in WSL or Git Bash.

2. [Fork the repository](https://github.com/python-gsoc/python-gsoc.github.io/fork)
   on GitHub, then clone your fork:

    ```sh
    git clone https://github.com/<your-username>/python-gsoc.github.io.git
    cd python-gsoc.github.io
    ```

3. Install the project (once). This creates `.venv/` and sets up the checks
   that run before each commit:

    ```sh
    uv run just install
    ```

4. Start the local site and open <http://localhost:11111>:

    ```sh
    uv run just serve
    ```

    The local site reads `data/sub_orgs/` only when it starts: after adding or
    changing a sub-org file, press Ctrl+C and run it again.

Tip: after `source .venv/bin/activate` (in Git Bash:
`source .venv/Scripts/activate`), the commands work without `uv run`, as
`just serve` and so on.

### Add or change a sub-org

The Project Ideas page lists the sub-orgs taking part this year. A sub-org is
added once the Python org admins have accepted it (see [Info for
Sub-orgs](https://python-gsoc.org/mentors.html#sub-orgs)); its sub-org admin
usually opens the pull request.

1. Add the logo to `content/logos/`.
2. Create `data/sub_orgs/<short-name>.yaml` with the sub-org's name,
   description, logo, ideas page and contacts.
3. Restart `uv run just serve` and check the card at
   <http://localhost:11111/ideas.html>.
4. Open a pull request (see below) titled with the sub-org name, such as
   "Add Example Org".

[data/sub_orgs/README.md](data/sub_orgs/README.md) has a complete example file
and the rules each field must follow. To change a sub-org, edit its file; to
remove one, delete its file.

### Open a pull request

1. Create a branch: `git switch -c add-example-org`.
2. Add or change the sub-org as described above, and look at its card in the
   local site.
3. Run `uv run just check`. It runs the same checks as the pull request: code
   and text style, spelling, tests, and every link and image inside the site.
4. Commit. The checks that run on commit may fix formatting by themselves; if
   the commit stops with "files were modified by this hook", run `git add` on
   those files and commit again.
5. Push the branch to your fork and open a pull request against `main` of
   [python-gsoc/python-gsoc.github.io](https://github.com/python-gsoc/python-gsoc.github.io).
   Say which sub-org it is, and for a change, what changed.

Run `uv run just` on its own to list every task, including the single checks
(`lint`, `test`, `linkcheck`).

## Maintainers

[MAINTAINING.md](MAINTAINING.md) is for the Python org admins who run the site:
how it is built and published, reviewing pull requests, and starting a new
year.

## License

The text of this site is licensed under CC-BY-4.0; see [LICENSE.md](LICENSE.md).
