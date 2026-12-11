# TODO

Decisions behind these items are in [ENTRY_POINT.md](ENTRY_POINT.md).

## v0 (canary test)
- [ ] `_record`: add one report entry per element (`_deidentify.py`)
- [ ] Private Creator pass after the walk: remove creators whose block is empty (`_deidentify.py`)
- [ ] `_replace_uid`: new UID from an old-to-new map that lasts one `deidentify` call (`action_codes.py`)
- [ ] Wildcard rows: make `WildcardTag.action` an `ActionCode`, give it an `apply`, add the rows to `_TAGLIST` (`tags.py`, `_deidentify.py`). `_record` must then look up their keywords in `RepeatersDictionary`
- [ ] Inside a D (dummy) Sequence, remove private elements and Private Creators (`action_codes.py`)
- [ ] Add `src/shrub/__init__.py` and switch imports from `src.shrub` to the package
- [ ] Canary test: run `basic_profile.json` through `deidentify`, no canary value survives except on U (new UID) rows

## Cleaning
- [x] `_clean` for C (clean) on text, OB and Sequences (`action_codes.py`)
- [ ] Tests for `_clean` (user)
- [x] Turn on Clean Descriptors in `_deidentify.py`
- [ ] C (clean) for DA/DT/TM: shift dates under Modified Dates (`action_codes.py`)
- [ ] Vendor names in `SafeWords` (SIEMENS, PHILIPS, CANON, HITACHI, GE): rejected as surnames, but Manufacturer passes through anyway
- [ ] Numeric tokens such as 5MM, B1000, 1.25MM: decide whether `_clean` allows patterns

## After v0
- [ ] Dummy values for UI and numeric VRs
- [ ] Longitudinal Temporal Information Modified (0028,0303): `UNMODIFIED` with Full Dates, `MODIFIED` with Modified Dates
- [ ] Fix `drop_tags_with_keeps`: it compares an `ActionCode` to `"K"`, so it drops nothing (`tags.py`)
- [ ] Add each tag's keyword from `part06.xml` to the dicts
- [ ] Check the lab's diffusion tags against the safe private list
- [ ] Strip "(see Note 11)" from the Icon Image Sequence name in `_phi_dict.py` (generator)
- [ ] Deep nesting fixture: several Items per Sequence, Sequences inside Sequences
- [ ] Random DICOM generator from PS3.5 rules
- [ ] Property tests with hypothesis: no canary survives, running twice changes nothing, one UID maps to one UID
