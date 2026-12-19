"""Checks on the sub-org data files and the rules they must follow."""

from pathlib import Path

import pytest
import yaml
from conftest import FIXTURE_SUB_ORGS

from sub_orgs import LOGOS_DIR, SUB_ORGS_DIR, SubOrgError, load_sub_org, load_sub_orgs

VALID = yaml.safe_load((FIXTURE_SUB_ORGS / "example-org.yaml").read_text(encoding="utf-8"))


def write(tmp_path: Path, data: object) -> Path:
    path = tmp_path / "some-org.yaml"
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    return path


def test_real_sub_org_files_are_valid():
    for sub_org in load_sub_orgs(SUB_ORGS_DIR):
        assert sub_org["name"]


def test_sample_sub_orgs_load_in_file_name_order():
    sub_orgs = load_sub_orgs(FIXTURE_SUB_ORGS)
    assert [sub_org["slug"] for sub_org in sub_orgs] == ["example-org", "minimal-org"]
    assert sub_orgs[0]["ideas_url"] == "https://example.org/gsoc/ideas"
    assert sub_orgs[1]["source_url"] is None


def test_sample_logos_exist():
    for sub_org in load_sub_orgs(FIXTURE_SUB_ORGS):
        assert (LOGOS_DIR / sub_org["logo"]).is_file()


@pytest.mark.parametrize("field", ["name", "description", "logo", "ideas_url", "contacts"])
def test_required_field_missing(tmp_path, field):
    data = {key: value for key, value in VALID.items() if key != field}
    with pytest.raises(SubOrgError, match=field):
        load_sub_org(write(tmp_path, data))


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("name", "   "),
        ("ideas_url", "example.org/ideas"),
        ("source_url", "not a url"),
        ("logo", "../secrets.png"),
        ("logo", "logo.exe"),
        ("contacts", []),
        ("contacts", [{"label": "Chat", "url": "slack.example.org"}]),
        ("contacts", [{"label": "List", "url": "mentors@example.org"}]),
        ("contacts", [{"label": "", "url": "https://example.org"}]),
        ("contacts", [{"label": "Chat", "url": 'https://example.org" onmouseover="x'}]),
        ("twitter", "@example"),
    ],
)
def test_invalid_value_is_rejected(tmp_path, field, value):
    with pytest.raises(SubOrgError, match=field):
        load_sub_org(write(tmp_path, {**VALID, field: value}))


def test_logo_file_must_exist(tmp_path):
    with pytest.raises(SubOrgError, match="not found"):
        load_sub_org(write(tmp_path, {**VALID, "logo": "no-such-logo.png"}))


def test_broken_yaml_is_reported_with_the_file_name(tmp_path):
    path = tmp_path / "broken.yaml"
    path.write_text("name: [unclosed", encoding="utf-8")
    with pytest.raises(SubOrgError, match=r"broken\.yaml"):
        load_sub_org(path)


def test_empty_file_is_rejected(tmp_path):
    path = tmp_path / "empty.yaml"
    path.write_text("", encoding="utf-8")
    with pytest.raises(SubOrgError):
        load_sub_org(path)


def test_logo_extension_may_be_uppercase(tmp_path):
    logos = tmp_path / "logos"
    logos.mkdir()
    (logos / "Example.PNG").write_bytes(b"")
    path = tmp_path / "data" / "some-org.yaml"
    path.parent.mkdir()
    path.write_text(yaml.safe_dump({**VALID, "logo": "Example.PNG"}), encoding="utf-8")
    assert load_sub_org(path, logos)["logo"] == "Example.PNG"


@pytest.mark.parametrize("name", ["Some Org.yaml", "SomeOrg.yaml", "-org.yaml", "org-.yaml"])
def test_file_name_must_be_a_simple_slug(tmp_path, name):
    path = tmp_path / name
    path.write_text(yaml.safe_dump(VALID), encoding="utf-8")
    with pytest.raises(SubOrgError, match="file name"):
        load_sub_org(path)
