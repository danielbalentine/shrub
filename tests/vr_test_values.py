"""Made-up, PHI-shaped input values per VR, for building test datasets."""

VR_TEST_VALUES = {
    "AE": "MERCYHOSP_CT1",
    "AS": "045Y",
    "CS": "M",
    "DA": "19650304",
    "DT": "20230615103045.123456+0000",
    "LO": "St. Mary Regional Medical Center",
    "LT": "Patient reports hx of hypertension; contact Dr. Whitfield, (555) 019-2837.",
    "OB": b"FAKE_CERT_BYTES_JOHNDOE_1234567890",
    "PN": "Doe^Jane^Marie^Dr^Jr",
    "SH": "MRN00219384",
    "ST": "Chart notes filed under Jane M. Doe, DOB 1965-03-04, room 214B.",
    "TM": "103045.123456",
    "UC": "DETECTOR-SN-88213-JOHNDOE-CALIBRATION-LOG-2023",
    "UI": "1.2.826.0.1.3680043.8.498.10812349871234981234",
    "UN": b"\x01\x02\x03PATIENT_DOE_JANE\x00",
    "UR": "http://hospital-pacs.example.org/records/doe-jane-19650304",
    "UT": (
        "Report generated for patient Jane M. Doe (MRN 00219384) on 2023-06-15 "
        "by Dr. Angela Whitfield at St. Mary Regional Medical Center."
    ),
}
