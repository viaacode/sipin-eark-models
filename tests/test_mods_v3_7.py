from pathlib import Path

import pytest

from eark_models.mods.v3_7 import Mods, Name, NameNoEtal, NamePart, Role
from eark_models.utils import parse_xml_tree

from tests.utils import count_object_contents, count_xml_contents

root = Path("tests/sip-examples")
mods_files = list(root.rglob("mods.xml"))


@pytest.mark.parametrize("mods_path", mods_files)
def test_mods_example_parsing(mods_path: Path):
    Mods.from_xml(mods_path)


@pytest.mark.parametrize("mods_path", mods_files)
def test_mods_example_completeness(mods_path: Path):
    root = parse_xml_tree(mods_path)
    mods = Mods.from_xml(mods_path)
    assert count_object_contents(mods) == count_xml_contents(root)


names_path = Path("tests/mods/mods_with_names.xml")


def test_mods_name_parsing():
    mods = Mods.from_xml(names_path)
    names = [p for p in mods.properties if isinstance(p, Name)]

    assert len(names) == 3
    assert [name.type for name in names] == ["personal", "corporate", None]

    personal = names[0].content
    assert isinstance(personal, NameNoEtal)
    name_parts = [o for o in personal.options if isinstance(o, NamePart)]
    assert [(p.type, p.text) for p in name_parts] == [
        ("family", "Janssens"),
        ("given", "Jan"),
    ]
    roles = [o for o in personal.options if isinstance(o, Role)]
    assert [(t.type, t.text) for t in roles[0].role_terms] == [
        ("text", "auteur"),
        ("code", "aut"),
    ]


def test_mods_name_completeness():
    root = parse_xml_tree(names_path)
    mods = Mods.from_xml(names_path)
    assert count_object_contents(mods) == count_xml_contents(root)
