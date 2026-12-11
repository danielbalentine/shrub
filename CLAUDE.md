## Overview
- Shrub is a DICOM de-identification tool that follows the latest NEMA DICOM Standard, so labs can say they de-identified to a named edition, for example "DICOM 2026e".
- It should be simple for someone who has never de-identified data, and adjustable for an expert.
- The Standard is at `https://www.dicomstandard.org/current`. It is huge. Keep Shrub's scope inside it and check that its guidance translates correctly to Shrub.

## Edition tracking
- NEMA releases a new edition about four times a year. Shrub stays current.
- `src/shrub/_version.py` holds `__dicom_version__`. Shrub's version is the edition it implements: Shrub 2026e implements DICOM 2026e.
- Generators write the edition into each generated dict's docstring.

## Generated dicts
The dicts in the table below are generated. Never hand-edit them. Change the generator and regenerate. `_safe_words.py` is not generated; it is maintained by hand.

| Script | Reads | Writes |
|---|---|---|
| `utils/generate_dicom_dict.py` | PS3.6 data element registries, PS3.7 command fields | `_dicom_dict.py`: `DicomDictionary`, `RepeatersDictionary` |
| `utils/generate_phi_dict.py` | PS3.15 Table E.1-1 | `_phi_dict.py`: `BasicProfileTags`, `WildcardTags` |
| `utils/generate_phi_dict.py` | PS3.15 Table E.3.10-1 | `_safe_private_dict.py`: `SafePrivateTags` |

- The scripts fetch the XML from `dicom.nema.org/.../current` and never save it.
- They warn if the XML's edition differs from `__dicom_version__`. Bump `_version.py` by hand after regenerating and passing the tests.
- Run `generate_dicom_dict.py` first, because `generate_phi_dict.py` checks its tags against `_dicom_dict.py`.
- After regenerating, run `tests/test_data_invariants.py`.
- `main.py` and `helmer_tags.py` are a lab-internal comparison script, not part of the package.

## Commands
Development runs in the rootless podman image `localhost/shrub-dev`, which holds Python and `requirements-dev.txt`. The repo is mounted at `/shrub` on each run, so run commands from the repo root.

- `./utils/build.sh`: rebuild the image. Only needed when `Containerfile` or `requirements-dev.txt` changes.
- `./utils/generate_dicts.sh`: regenerate the dicts and fixtures. Review with `git diff`.
- `./utils/test.sh`: run `tests/`. Arguments go to pytest, for example `./utils/test.sh tests/test_data_invariants.py -v`.

## Test fixtures
- About 10 dummy DICOM files mixing flat and nested public PHI tags and Sequences, private PHI tags and Sequences, and safe private tags and Sequences.
- All PHI is made up.
- Fixtures are built as JSON. After the user reviews them, they can be exported to `.dcm` with `pydicom.Dataset.from_json()`.
- They feed the integration tests. Canary tests use Shrub as a user would and check that no canary value survives.

## Where things are recorded
- Decisions: [ENTRY_POINT.md](ENTRY_POINT.md). Record each settled decision there with its date as soon as the user makes it. Don't record your own design choices as settled.
- Work items: [TODO.md](TODO.md).
- Feature status against the Standard: [FEATURES.md](FEATURES.md).

@ENTRY_POINT.md

## Current work
v0: the minimal path to the canary test. Don't pull parked items or edge cases back in until it passes.

## Code style
The user reads and edits this code by hand.
- One-line docstrings. Add a second line only when a return value needs explaining.
- A comment only where the code can't say it, in one line.
- No dates, decision pointers, Standard quotes or TODOs in code. Those go in ENTRY_POINT.md, FEATURES.md or TODO.md.
- Write action codes with their meaning: D (dummy), K (keep), X (remove), Z (empty), U (new UID), C (clean).

## Grilling
- Ask about one decision at a time. Offer to park a decision that would open several follow-ups.
- Quote the Standard from its text, not from memory, and name the edition and source. The user checks sources.
- For edge cases, recommend the simple, strict option.
