#!/usr/bin/env python
"""
Generate _dicom_dict.py from PS3.6 (data elements) and PS3.7 (command fields).

DicomDictionary: Tag (int, 0xggggeeee): (VR, VM, Name, Retired, Keyword)
RepeatersDictionary: the same for repeating groups, keyed by string, e.g. "50xx0022"

Adapted from pydicom's generate_dicom_dict.py, based on Rickard Holmberg's docbook_to_dict2013.py.
"""

import argparse
import importlib.util
import itertools
import os
from pathlib import Path
import xml.etree.ElementTree as ET
import urllib.request as urllib2

from pydicom.values import converters


_PKG_DIRECTORY = Path(__file__).parent.parent / "src" / "shrub"
PYDICOM_DICT_FILENAME = _PKG_DIRECTORY / "_dicom_dict.py"
SHRUB_VERSION_FILENAME = _PKG_DIRECTORY / "_version.py"
MAIN_DICT_NAME = "DicomDictionary: dict[int, tuple[str, str, str, str, str]]"
MASK_DICT_NAME = "RepeatersDictionary: dict[str, tuple[str, str, str, str, str]]"
BR = "{http://docbook.org/ns/docbook}"


def shrub_dicom_version():
    """Return `__dicom_version__`, loaded by file path since `src.shrub` isn't importable here."""
    spec = importlib.util.spec_from_file_location("_shrub_version", SHRUB_VERSION_FILENAME)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.__dicom_version__


def write_dict(fp, dict_name, attributes, tag_is_string):
    """Write `attributes` to `fp` as a dict named `dict_name`. RepeatersDictionary has string tags."""
    tag_content = '("{VR}", "{VM}", "{Name}", "{Retired}", "{Keyword}")'
    if tag_is_string:
        entry_format = f'"{{Tag}}": {tag_content}'
    else:
        entry_format = f"{{Tag}}: {tag_content}"

    fp.write(f"\n{dict_name} = {{\n    ")
    fp.write(",\n    ".join(entry_format.format(**attr) for attr in attributes))
    fp.write(",\n}\n")


def parse_header(header_row):
    """Return the column names from a table's header row."""
    field_names = []
    for x in header_row.iter(f"{BR}th"):
        if x.find(f"{BR}para").find(f"{BR}emphasis") is not None:  # noqa
            col_label = x.find(f"{BR}para").find(f"{BR}emphasis").text  # noqa
            field_names.append(col_label)

        else:  # the Retired column has an empty header
            field_names.append("Retired")

    return field_names


def parse_row(field_names, row):
    """Return one table row as {column name: cell text}. Cells may wrap text in <emphasis>."""
    cell_values = []
    for cell in row.iter(f"{BR}para"):
        value = cell.find(f"{BR}emphasis")
        if value is not None:
            if value.text is not None:
                cell_values.append(value.text.strip().replace("\u200b", ""))
            else:
                cell_values.append("")

        else:
            if cell.text is not None:
                cell_values.append(cell.text.strip().replace("\u200b", ""))
            else:
                cell_values.append("")

    return {k: v for k, v in zip(field_names, cell_values)}


def parse_docbook_table(book_root, caption):
    """Return the rows of the table with `caption` as dicts."""
    for table in book_root.iter(f"{BR}table"):
        if table.find(f"{BR}caption").text == caption:
            element = table.find(f"{BR}thead").find(f"{BR}tr")
            field_names = parse_header(element)

            return [
                parse_row(field_names, row)
                for row in table.find(f"{BR}tbody").iter(f"{BR}tr")
            ]


def setup_argparse():
    parser = argparse.ArgumentParser(
        description=(
            "Generate a new _dicom_dict.py file from Parts 6 and 7 of the "
            "DICOM Standard"
        ),
        usage="generate_dicom_dict.py [options]",
    )

    opts = parser.add_argument_group("Options")
    opts.add_argument(
        "--local",
        help=(
            "The path to the directory containing the XML files (used instead "
            "of downloading them)"
        ),
        type=str,
    )

    return parser.parse_args()


if __name__ == "__main__":
    args = setup_argparse()
    attrs = []

    if args.local:
        local_dir = Path(args.local)
        part_06 = (local_dir / "part06.xml").resolve(strict=True)
        part_07 = (local_dir / "part07.xml").resolve(strict=True)
    else:
        url = "https://dicom.nema.org/medical/dicom/current/source/docbook"
        url_06 = f"{url}/part06/part06.xml"
        url_07 = f"{url}/part07/part07.xml"
        print(f"Downloading '{url_06}'")
        part_06 = urllib2.urlopen(url_06)
        print(f"Downloading '{url_07}'")
        part_07 = urllib2.urlopen(url_07)
        print("Downloads complete, processing...")

    # The public and repeating group elements - Part 6
    tree = ET.parse(part_06)
    root = tree.getroot()

    dcm_version = root.find(f"{BR}subtitle")
    dcm_version = dcm_version.text.split()[2]
    lib_version = shrub_dicom_version()
    if lib_version != dcm_version:
        print(
            "Warning: '__dicom_version__' in src/shrub/_version.py is "
            f"'{lib_version}', needs to be updated to '{dcm_version}'"
        )

    title = "Registry of DICOM"
    attrs += parse_docbook_table(root, f"{title} Data Elements")
    attrs += parse_docbook_table(root, f"{title} File Meta Elements")
    attrs += parse_docbook_table(root, f"{title} Directory Structuring Elements")

    # Get the Command Group elements (0000,eeee) - Part 7
    tree = ET.parse(part_07)
    root = tree.getroot()
    command_attrs = parse_docbook_table(root, "Command Fields")
    for attr in command_attrs:
        attr["Name"] = attr["Message Field"]
        attr["Retired"] = ""

    retired_command_attrs = parse_docbook_table(root, "Retired Command Fields")
    for attr in retired_command_attrs:
        attr["Name"] = attr["Message Field"]
        attr["Retired"] = "Retired"

    attrs += command_attrs
    attrs += retired_command_attrs

    attrs = sorted(attrs, key=lambda x: x["Tag"])

    main_attributes = []
    mask_attributes = []

    for attr in attrs:
        group, elem = attr["Tag"][1:-1].split(",")

        # e.g. (FFFE,E000)
        if attr["VR"] == "See Note":
            attr["VR"] = "NONE"

        # e.g. (0018,1153), (0018,8150) and (0018,8151)
        attr["Name"] = attr["Name"].replace("µ", "u")

        # Retired placeholder elements that won't be used - note 3 in Part 6 of PS3.6
        # Examples: (0008,0202), (0018,0061)
        if not attr["Keyword"] and not attr["Name"]:
            attr["Name"] = "Retired-blank"
            attr["Retired"] = "Retired"
            if not attr["VR"]:
                attr["VR"] = "OB"

            if not attr["VM"]:
                attr["VM"] = "1"

        # some new tags don't have the retired entry (2019)
        if "Retired" not in attr:
            attr["Retired"] = ""
        # e.g. (0014,0023) and (0018,9445)
        elif attr["Retired"] in ["RET", "RET - See Note"]:
            attr["Retired"] = "Retired"
        # since 2019 the year is added, e.g. RET(2007)
        elif attr["Retired"].startswith("RET ("):
            attr["Retired"] = "Retired"
        # e.g. (0008,0102), (0014,0025), (0040,A170)
        elif attr["Retired"] in ["DICOS", "DICONDE", "See Note"]:
            attr["Retired"] = ""

        # e.g. (0028,1200)
        attr["VM"] = attr["VM"].split(" or ")[0]

        # handle retired 'repeating group' tags
        # e.g. (50xx,eeee) or (gggg,31xx)
        if "x" in group or "x" in elem:
            attr["Tag"] = group + elem
            mask_attributes.append(attr)
        else:
            attr["Tag"] = f"0x{group}{elem}"
            main_attributes.append(attr)

    with open(PYDICOM_DICT_FILENAME, "w") as f:
        f.write(
            '"""DICOM data dictionary auto-generated by '
            f"{os.path.basename(__file__)}\n\n"
            f"DICOM Standard edition: {dcm_version} (PS3.6, PS3.7)\n"
            '"""\n\n'
        )
        f.write("# Each dict entry is Tag: (VR, VM, Name, Retired, Keyword)")
        write_dict(f, MAIN_DICT_NAME, main_attributes, tag_is_string=False)
        write_dict(f, MASK_DICT_NAME, mask_attributes, tag_is_string=True)

    nr_tags = len(main_attributes) + len(mask_attributes)
    print(f"Processing completed, wrote {nr_tags} tags")

    print("Checking that all VRs are supported...")
    for attr in itertools.chain(main_attributes, mask_attributes):
        vr = attr["VR"]
        tag = attr["Tag"]
        try:
            # (FFFE,E000), (FFFE,E00D) and (FFFE,E0DD) have no VR
            assert vr in converters or vr == "NONE"
        except AssertionError:
            print(f"Warning: the VR '{vr}' for tag {tag} is not implemented")

    print("VR checks complete")
