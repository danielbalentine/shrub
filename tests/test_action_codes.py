"""Unit tests for src/shrub/action_codes.py"""

from pydicom import Dataset, FileDataset, Sequence
from pydicom.tag import Tag

from src.shrub._dicom_dict import DicomDictionary
from src.shrub._phi_dict import BasicProfileTags
from src.shrub.action_codes import ActionCode
from src.shrub.tags import StandardTag
from src.shrub.vr_values import VR_DUMMY_VALUES, VR_EMPTY_VALUES
from tests.vr_test_values import VR_TEST_VALUES

ACCESSION_NUMBER = Tag(0x00080050)
REFERENCED_PATIENT_SEQUENCE = Tag(0x00081120)


def create_dicom_file(tags: list) -> FileDataset:
    """Create a FileDataset holding a PHI-shaped test value for each tag."""
    ds = FileDataset(None, {})
    ds.SeriesDescription = "TEST"
    for tag in tags:
        vr = DicomDictionary[tag][0]
        ds.add_new(tag, vr, VR_TEST_VALUES.get(vr))
    return ds


def apply_action(ds: Dataset, tag: Tag, code: str) -> None:
    """Apply action `code` to `tag` in `ds`, whatever the tag's Basic Profile code is."""
    standard_tag = StandardTag(tag, BasicProfileTags[tag])
    standard_tag.action = ActionCode(code)
    standard_tag.apply(ds)


def test_replace_empty():
    ds = create_dicom_file([ACCESSION_NUMBER])
    apply_action(ds, ACCESSION_NUMBER, "Z")

    vr = DicomDictionary[ACCESSION_NUMBER][0]
    assert ds[ACCESSION_NUMBER].value == VR_EMPTY_VALUES[vr]
    assert ds[ACCESSION_NUMBER].VR == vr


def test_replace_dummy():
    ds = create_dicom_file([ACCESSION_NUMBER])
    apply_action(ds, ACCESSION_NUMBER, "D")

    vr = DicomDictionary[ACCESSION_NUMBER][0]
    assert ds[ACCESSION_NUMBER].value == VR_DUMMY_VALUES[vr]
    assert ds[ACCESSION_NUMBER].VR == vr


def test_remove():
    ds = create_dicom_file([ACCESSION_NUMBER])
    apply_action(ds, ACCESSION_NUMBER, "X")

    assert ACCESSION_NUMBER not in ds


def test_remove_sequence():
    """X (remove) on a Sequence removes it and everything inside it."""
    item = Dataset()
    item.PatientName = "Doe^Jane^Marie"
    item.PatientID = "MRN00219384"

    ds = FileDataset(None, {})
    ds.SeriesDescription = "TEST"
    ds.add_new(REFERENCED_PATIENT_SEQUENCE, "SQ", Sequence([item]))
    apply_action(ds, REFERENCED_PATIENT_SEQUENCE, "X")

    assert REFERENCED_PATIENT_SEQUENCE not in ds
