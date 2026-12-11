# De-identification features

What the DICOM Standard asks of a de-identifier, and how far Shrub has got.
The list comes from a read of every Part of DICOM 2026d. Shrub's dicts are now generated from 2026e.

Status values:
- **done**: Shrub does this and a test covers it.
- **in progress**: code exists, but `deidentify` doesn't pass the canary test yet.
- **data only**: the generated dicts hold it, but no code applies it.
- **not started**
- **n/a**: doesn't apply to a library.

Decisions about how Shrub behaves are in [ENTRY_POINT.md](ENTRY_POINT.md). Open work is in [TODO.md](TODO.md).

## Profile and conformance

| Feature | Standard | Status | Note |
|---|---|---|---|
| Basic Application Level Confidentiality Profile | PS3.15 §E.1, §E.2 | in progress | `deidentify` in `_deidentify.py` |
| Table E.1-1 per-attribute actions | PS3.15 Table E.1-1 | in progress | `BasicProfileTags`, `StandardTag`, `TagList` |
| Public tags outside Table E.1-1 | PS3.15 §E.1.1 Notes | done | Passed through unchanged, by design |
| Conformance Statement | PS3.15 §E.1.3; PS3.2 Annex N | not started | Must name the Options and Shrub's readings (D (dummy) Sequences, `chain[0]`) |
| Options override the Profile | PS3.15 §E.1.1, §E.3 | in progress | `TagList.add_tag` swaps in the Option's code |

## Action codes

| Feature | Standard | Status | Note |
|---|---|---|---|
| D (dummy) | Table E.1-1a | in progress | No dummy value yet for UI or numeric VRs |
| D (dummy) on a Sequence | Table E.1-1a; §E.1.1 | in progress | Shrub's reading: every public element inside gets D, private elements are removed |
| Z (empty) | Table E.1-1a | done | |
| X (remove) | Table E.1-1a | done | On a Sequence, removes all Items |
| K (keep) | Table E.1-1a; §E.1.1 | in progress | On a Sequence, the walker recurses into each Item |
| C (clean) | Table E.1-1a; §E.1.1 | not started | Only Options use it |
| U (new UID) | Table E.1-1a | not started | Two rows still need it under Retain UIDs |
| Conditional codes (X/Z, X/D, Z/D, X/Z/D, X/Z/U*) | Table E.1-1a; PS3.5 §7.4 | in progress | Shrub takes `chain[0]`, see below |
| An action covers the whole Sequence | §E.1.1 | in progress | X, Z and D stop the walk, K recurses |

### Conditional codes

X/Z/D means "X unless Z or D is required to maintain IOD conformance (Type 3 versus Type 2 versus Type 1)".
A tag's Type depends on the IOD and on the Sequence it sits in, so choosing correctly needs PS3.3.
Shrub takes the first code, which is always the most protective, so it never leaks more but can drop a required attribute.

An IOD-aware resolver would look up:
1. The SOP Class UID (0008,0016) in PS3.4 Table B.5-1, to find the IOD.
2. The IOD's module table in PS3.3 Annex A, to find its modules.
3. Each module's attribute table in PS3.3 Annex C, to find the tag's Type.
4. The action the Type allows: X (remove) for Type 3, Z (empty) for Type 2, D (dummy) for Type 1.

1C and 2C conditions are written as prose, so each would need hand-coding.

## Marking a dataset as de-identified

| Feature | Standard | Status | Note |
|---|---|---|---|
| Patient Identity Removed (0012,0062) = YES | PS3.15 §E.1.1 | not started | |
| De-identification Method (0012,0063) and Code Sequence (0012,0064) | PS3.15 §E.1.1; PS3.16 CID 7050 | not started | One code per Profile and Option |
| Longitudinal Temporal Information Modified (0028,0303) | PS3.15 §E.3.6 | not started | |
| Burned In Annotation (0028,0301), Recognizable Visual Features (0028,0302) | PS3.15 §E.3.1, §E.3.2 | not started | |
| Shrub as Contributing Equipment (code 109104) | PS3.3 §C.12.1.1.5 | not started | |

## UIDs

| Feature | Standard | Status | Note |
|---|---|---|---|
| Replace SOP Instance UID and references | PS3.15 §E.1.1 | not started | Off by default: Retain UIDs is on |
| Consistent replacement UIDs | PS3.15 §E.1.1, §E.1.3 | not started | One old-to-new map per `deidentify` call |
| Valid UID format | PS3.5 §9.1 | not started | |
| Structural UIDs never replaced | PS3.15 §E.3.9 | data only | SOP Class and Transfer Syntax UIDs aren't in the table |
| Linked UID pairs stay linked | PS3.3, PS3.4 §B.4.1.3 | not started | |
| Retain UIDs Option | PS3.15 §E.3.9 | in progress | On by default |

## Dates and times

| Feature | Standard | Status | Note |
|---|---|---|---|
| Basic Profile date handling | Table E.1-1 | in progress | |
| Retain Longitudinal Temporal Information, Full Dates | PS3.15 §E.3.6 | data only | Mutually exclusive with Modified Dates, enforced in `TagList` |
| Retain Longitudinal Temporal Information, Modified Dates | PS3.15 §E.3.6 | data only | Needs C (clean), i.e. date shifting |
| Timezone Offset From UTC (0008,0201) | PS3.3 §C.12.1.1.8 | not started | |

## Private attributes

| Feature | Standard | Status | Note |
|---|---|---|---|
| Basic Profile removes all private attributes | Table E.1-1; §E.3.10 | in progress | `_process_private` |
| Retain Safe Private Option | PS3.15 §E.3.10, Table E.3.10-1 | in progress | On by default; `SafePrivateTag` |
| Private Data Element Characteristics Sequence (0008,0300) | PS3.3 §C.12.1.1.7 | not started | Parked |
| Find the Private Creator for an element | PS3.5 §7.8.1 | in progress | Same Dataset or Item only |
| Remove a Private Creator whose block is empty | PS3.5 §7.8.1 | not started | |
| Standard attributes inside private Sequences | PS3.5 §7.8.2 | not started | |
| Private references from other attributes | PS3.3 §10.17.1.2 | not started | |
| Raw Data and other opaque private payloads | PS3.3 §C.19.1 | not started | |

## Sequences

| Feature | Standard | Status | Note |
|---|---|---|---|
| Walk every nesting level | PS3.15 §E.1 | in progress | `_walk` |
| Original and Modified Attributes Sequences | PS3.3 §C.12.1.1.9 | data only | X (remove) |
| Contributing Equipment Sequence (0018,A001) | PS3.3 §C.12.1.1.5 | not started | |
| Instance Origin Status (0400,0600) | PS3.3 §C.12.1.1.10 | data only | X (remove) |

## Pixel data and images

| Feature | Standard | Status | Note |
|---|---|---|---|
| Clean Pixel Data Option | PS3.15 §E.3.1 | not started | |
| Clean Recognizable Visual Features Option | PS3.15 §E.3.2 | not started | |
| Burned In Annotation meaning per IOD | PS3.3 §C.7.6.1 and others | not started | |
| Images whose content identifies | PS3.3 §C.8.12.13 | not started | |
| Icon Image Sequence (0088,0200) | Table E.1-1 | data only | X (remove) |
| Overlays and Curves | Table E.1-1 wildcard rows | data only | `WildcardTag` isn't in `_TAGLIST` yet |
| Sensitive Content Code Sequence (0008,001D) | PS3.3 §C.12.1.1.11 | not started | |

## Options

| Feature | Standard | Status | Note |
|---|---|---|---|
| Clean Graphics | PS3.15 §E.3.3 | data only | |
| Clean Structured Content | PS3.15 §E.3.4 | not started | Table E.3.4-1 isn't generated |
| Clean Descriptors | PS3.15 §E.3.5 | data only | |
| Retain Patient Characteristics | PS3.15 §E.3.7 | data only | |
| Retain Device Identity | PS3.15 §E.3.8 | data only | |
| Retain Institution Identity | PS3.15 §E.3.11 | data only | |

## Other

| Feature | Standard | Status | Note |
|---|---|---|---|
| Encapsulated documents | §E.1.1 Notes; PS3.3 §C.24.2 | data only | D (dummy) replaces the document with `b'\x00'` |
| Digital signatures | §E.1.1 Notes | data only | X (remove) |
| File Meta Information and preamble | PS3.10 §7.1 | not started | |
| DICOMDIR, Group 0004 and file names | PS3.10 §8 | not started | |
| Group Length elements | PS3.5 §7.2 | not started | |
| Encrypted Attributes and re-identification | PS3.15 §E.1.2 | not started | |
| Clinical trial attributes | PS3.3 §C.7.1.3 | data only | |
| WADO-URI, thumbnails, coercion, audit | PS3.18, PS3.4, PS3.15 §A.5 | n/a | Shrub is a library |
| Inventory objects | PS3.17 §YYYY | not started | |
