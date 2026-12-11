"""Replacement values per VR for D (dummy) and Z (empty)."""

from pydicom.sequence import Sequence

# Only the VRs that D (dummy) tags in Table E.1-1 use.
VR_DUMMY_VALUES = {
    'AE': 'ANONYMIZED',
    'AS': '000Y',
    'CS': 'ANON',
    'DA': '19000101',
    'DT': '19000101000000.000000',
    'LO': 'ANONYMIZED',
    'LT': 'ANONYMIZED',
    'OB': b'\x00',
    'PN': 'ANONYMIZED^ANONYMIZED',
    'SH': 'ANON',
    'ST': 'ANONYMIZED',
    'TM': '000000.000000',
    'UC': 'ANONYMIZED',
    'UN': b'',
    'UR': 'http://anonymized.invalid/',
    'UT': 'ANONYMIZED',
}

VR_EMPTY_VALUES = {
    # text
    'AE': '', 'AS': '', 'CS': '', 'DA': '', 'DT': '', 'LO': '', 'LT': '',
    'PN': '', 'SH': '', 'ST': '', 'TM': '', 'UC': '', 'UI': '', 'UR': '', 'UT': '',
    # binary
    'OB': b'', 'OD': b'', 'OF': b'', 'OL': b'', 'OV': b'', 'OW': b'', 'UN': b'',
    # numeric: empty is None, not 0
    'DS': None, 'FL': None, 'FD': None, 'IS': None,
    'SL': None, 'SS': None, 'SV': None, 'UL': None, 'US': None, 'UV': None,
    'SQ': Sequence([]),
}
