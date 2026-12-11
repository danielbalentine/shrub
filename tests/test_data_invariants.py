"""Facts about the generated dicts that the code relies on. Rerun after regenerating."""

from src.shrub._dicom_dict import DicomDictionary
from src.shrub._phi_dict import BasicProfileTags
from src.shrub.vr_values import VR_DUMMY_VALUES


def test_basic_profile_action_codes():
    """K (keep) and C (clean) only come from Options, never from the Basic Profile."""
    basic_profile_actions = {row[3] for row in BasicProfileTags.values()}
    assert basic_profile_actions == {
        'Z', 'Z/D', 'X', 'X/D', 'X/Z', 'X/Z/D', 'X/Z/U*', 'D', 'U',
    }


def test_every_d_tag_vr_has_a_dummy_value():
    """Only SQ and UI lack a dummy value. A new VR on a D (dummy) tag fails here."""
    d_tags = [tag for tag, row in BasicProfileTags.items() if row[3] == 'D']
    vrs = {DicomDictionary[tag][0] for tag in d_tags}
    assert vrs - set(VR_DUMMY_VALUES) == {'SQ', 'UI'}
