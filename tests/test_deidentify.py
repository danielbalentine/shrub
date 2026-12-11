""" Unit tests for src/shrub/_deidentify.py"""

from pydicom import FileDataset
from pydicom.tag import Tag

from src.shrub._dicom_dict import DicomDictionary
from src.shrub._deidentify import deidentify
from tests.vr_test_values import VR_TEST_VALUES

ACCESSION_NUMBER = Tag(0x00080050)

def create_dicom_file(tags: list) -> FileDataset:
    """Create a FileDataset holding a PHI-shaped test value for each tag."""
    ds = FileDataset(None, {})
    ds.SeriesDescription = "TEST"
    ds.ImageType = ["ORIGINAL"]
    for tag in tags:
        vr = DicomDictionary[tag][0]
        ds.add_new(tag, vr, VR_TEST_VALUES.get(vr))
    return ds

def test_simple_file():

    ds = create_dicom_file([ACCESSION_NUMBER])

    report = deidentify(ds)

    assert report["Z"][0]["tag"] == ACCESSION_NUMBER
