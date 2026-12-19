# Sub-orgs on the Project Ideas page

Each accepted sub-org is one file in this folder. The Project Ideas page shows a
card for every `*.yaml` file here, in a random order on each visit.

To set up a local copy of the site and open a pull request, see "Contributing"
in the [main README](../../README.md#contributing).

## Add a sub-org

1. Put the logo in `content/logos/` (PNG, JPG, SVG, GIF or WebP; about 256
   pixels wide).
2. Create `data/sub_orgs/<short-name>.yaml`. The name uses lowercase letters
   and digits, with single `-` or `_` between words, such as `example-org.yaml`:

    ```yaml
    name: Example Org
    description: >-
      One paragraph about the project: what it does, who uses it,
      and why a contributor would enjoy working on it.
    logo: example-org.png
    ideas_url: https://example.org/gsoc/ideas
    source_url: https://example.org/source
    contacts:
      - label: Chat
        url: https://example.org/chat
      - label: Mailing List
        url: mailto:mentors@example.org
    ```

3. Run `uv run just serve` and look at <http://localhost:11111/ideas.html>.
   If it was already running, stop and start it again: it reads this
   folder only when it starts.
4. Run `uv run just check`, then open a pull request titled with the sub-org
   name, such as "Add Example Org".

To change a sub-org, edit its file. To remove one, delete its file, and its logo
too unless an archived year still uses it (search `content/archive/` for the
file name).

## Rules

The build stops with a message naming the file if any of these is not met:

| Field         | Required | Rule                                                                 |
| ------------- | -------- | -------------------------------------------------------------------- |
| `name`        | yes      | Not empty.                                                           |
| `description` | yes      | Not empty. Plain text.                                               |
| `logo`        | yes      | The name of a file that exists in `content/logos/`.                  |
| `ideas_url`   | yes      | Full address starting with `https://` or `http://`.                  |
| `source_url`  | no       | Full address starting with `https://` or `http://`.                  |
| `contacts`    | yes      | At least one entry, each with a `label` and a `url`.                 |
| contact `url` | yes      | Starts with `https://`, `http://`, `mailto:`, `irc://` or `ircs://`. |

Any other field is rejected, which catches misspelled field names.

## Start a new year

Delete the `*.yaml` files in this folder once the finished year has been archived
(see "Starting a new year" in [MAINTAINING.md](../../MAINTAINING.md#starting-a-new-year)).
