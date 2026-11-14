from pathlib import Path
import xml.etree.ElementTree as ET

import pytest

from eark_models.mods.v3_7 import (
    AccessCondition,
    AlternativeName,
    Area,
    DateIssued,
    DigitalOrigin,
    Location,
    Mods,
    ModsCollection,
    Name,
    NameEtal,
    NameIdentifier,
    NameNoEtal,
    NamePart,
    Note,
    Part,
    PartExtent,
    Role,
    Subject,
    HierarchicalGeographic,
    TitleInfo,
)
from eark_models.utils import InvalidXMLError, parse_xml_tree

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


all_elements_path = Path("tests/mods/mods_all_elements.xml")


def test_mods_collection_parsing():
    collection = ModsCollection.from_xml(all_elements_path)
    assert len(collection.mods) == 2

    mods = collection.mods[0]
    names = list(mods.names)
    assert isinstance(names[0].content, NameNoEtal)
    options = names[0].content.options
    assert [type(o) for o in options] == [NamePart, NameIdentifier, AlternativeName]
    assert isinstance(names[1].content, NameEtal)
    assert names[1].content.etal.text == "et al."

    subject = next(p for p in mods.properties if isinstance(p, Subject))
    geographic = next(
        p for p in subject.properties if isinstance(p, HierarchicalGeographic)
    )
    area = geographic.properties[-1]
    assert isinstance(area, Area)
    assert (area.text, area.area_type) == ("Haven", "haven")

    location = next(p for p in mods.properties if isinstance(p, Location))
    assert location.physical_locations[0].xlink_href == "https://example.org/isil"

    access_conditions = [p for p in mods.properties if isinstance(p, AccessCondition)]
    assert access_conditions[0].text == "CC BY 4.0"
    assert access_conditions[1].text is None
    assert [el.tag for el in access_conditions[1].content] == [
        "{https://example.org/extension}restriction"
    ]

    part = next(p for p in mods.properties if isinstance(p, Part))
    extent = next(p for p in part.properties if isinstance(p, PartExtent))
    assert (part.order, extent.total) == (2, 4)


def test_mods_collection_completeness():
    root = parse_xml_tree(all_elements_path)
    collection = ModsCollection.from_xml(all_elements_path)
    assert count_object_contents(collection) == count_xml_contents(root)


def test_mods_invalid_vocabulary_value():
    root = ET.fromstring(
        '<digitalOrigin xmlns="http://www.loc.gov/mods/v3">scanned</digitalOrigin>'
    )
    with pytest.raises(InvalidXMLError):
        DigitalOrigin.from_xml_tree(root)


def test_mods_part_extent_empty_total():
    root = ET.fromstring('<extent xmlns="http://www.loc.gov/mods/v3"><total/></extent>')
    with pytest.raises(InvalidXMLError):
        PartExtent.from_xml_tree(root)


def test_mods_name_empty_etal():
    root = ET.fromstring(
        '<name xmlns="http://www.loc.gov/mods/v3"><etal/>'
        '<role><roleTerm type="code">aut</roleTerm></role></name>'
    )
    name = Name.from_xml_tree(root)
    assert isinstance(name.content, NameEtal)
    assert name.content.etal.text == ""
    assert [type(o) for o in name.content.options] == [Role]
