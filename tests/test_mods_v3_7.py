from pathlib import Path
import xml.etree.ElementTree as ET

import pytest

from eark_models.mods.v3_7 import (
    DateIssued,
    Mods,
    Name,
    NameNoEtal,
    NamePart,
    Note,
    Role,
    Subject,
    TitleInfo,
)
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


def test_mods_xlink_attributes():
    root = ET.fromstring(
        '<note xmlns="http://www.loc.gov/mods/v3" xmlns:x="http://www.w3.org/1999/xlink"'
        ' x:href="https://example.org/note" x:title="Noot">tekst</note>'
    )
    note = Note.from_xml_tree(root)
    assert (note.xlink_href, note.xlink_title) == ("https://example.org/note", "Noot")


def test_mods_date_key_date():
    root = ET.fromstring(
        '<dateIssued xmlns="http://www.loc.gov/mods/v3" encoding="edtf" keyDate="yes">1895</dateIssued>'
    )
    assert DateIssued.from_xml_tree(root).key_date == "yes"


def test_mods_title_info_attributes():
    root = ET.fromstring(
        '<titleInfo xmlns="http://www.loc.gov/mods/v3" otherType="volgnummer" altRepGroup="t1" ID="title-1"'
        ' displayLabel="Titel"><title>Het Volk</title></titleInfo>'
    )
    title_info = TitleInfo.from_xml_tree(root)
    assert (
        title_info.other_type,
        title_info.alt_rep_group,
        title_info.id,
        title_info.display_label,
    ) == ("volgnummer", "t1", "title-1", "Titel")


def test_mods_subject_display_label():
    root = ET.fromstring(
        '<subject xmlns="http://www.loc.gov/mods/v3" displayLabel="Onderwerp"><topic>Pers</topic></subject>'
    )
    assert Subject.from_xml_tree(root).display_label == "Onderwerp"
