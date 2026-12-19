"""Load and validate the sub-organization entries shown on the Project Ideas page.

Each accepted sub-org is one YAML file in ``data/sub_orgs/``. The build fails with a
readable message if a file is malformed, so a bad entry never reaches the live site.
"""

import re
from pathlib import Path
from typing import Annotated

import yaml
from pydantic import BaseModel, ConfigDict, Field, HttpUrl, StringConstraints, ValidationError

ROOT = Path(__file__).resolve().parent
SUB_ORGS_DIR = ROOT / "data" / "sub_orgs"
LOGOS_DIR = ROOT / "content" / "logos"

NonEmptyStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class Contact(BaseModel):
    """A way to reach the sub-org, e.g. chat, a mailing list or an email address."""

    model_config = ConfigDict(extra="forbid")

    label: NonEmptyStr
    # A full address. "slack.example.org" or a bare e-mail address would be read
    # by browsers as a page of this site and lead nowhere.
    url: Annotated[str, StringConstraints(pattern=r"^(https?://|mailto:|ircs?://)[^\s\"'<>]+$")]


class SubOrg(BaseModel):
    """One sub-org card on the Project Ideas page."""

    model_config = ConfigDict(extra="forbid")

    name: NonEmptyStr
    description: NonEmptyStr
    logo: Annotated[str, StringConstraints(pattern=r"(?i)^[\w.-]+\.(png|jpg|jpeg|svg|gif|webp)$")]
    ideas_url: HttpUrl
    source_url: HttpUrl | None = None
    contacts: list[Contact] = Field(min_length=1)


class SubOrgError(ValueError):
    """A sub-org data file is invalid."""


# File names become part of the page address (ideas.html#sub-org-<name>).
FILE_NAME = re.compile(r"^[a-z0-9]+([-_][a-z0-9]+)*\.yaml$")


def load_sub_org(path: Path, logos_dir: Path = LOGOS_DIR) -> dict:
    """Read one sub-org file and return it as plain template data."""
    if not FILE_NAME.match(path.name):
        raise SubOrgError(f"{path}: use lowercase letters, digits, '-' or '_' in the file name")
    try:
        sub_org = SubOrg.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
    except (yaml.YAMLError, ValidationError) as error:
        raise SubOrgError(f"{path}: {error}") from error
    if not (logos_dir / sub_org.logo).is_file():
        raise SubOrgError(f"{path}: logo '{sub_org.logo}' not found in {logos_dir}")
    return {"slug": path.stem, **sub_org.model_dump(mode="json")}


def load_sub_orgs(directory: Path = SUB_ORGS_DIR, logos_dir: Path = LOGOS_DIR) -> list[dict]:
    """Read every ``*.yaml`` file in ``directory``, sorted by file name."""
    return [load_sub_org(path, logos_dir) for path in sorted(directory.glob("*.yaml"))]
