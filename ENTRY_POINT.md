# Entry points

Decisions about Shrub's public functions, made in grilling sessions with the user. A question is settled only once the user answers it.

## Public API

`src/shrub/__init__.py` re-exports the public API. Modules with a leading underscore are internal.

| Name | Defined in | Status |
|---|---|---|
| `deidentify` | `src/shrub/_deidentify.py` | In progress |

## `deidentify`

### Settled

**Calling it**
- Takes a `pydicom.Dataset`. The caller reads and writes files with pydicom. (2026-11-20)
- `from shrub import deidentify`, then `deidentify(ds)`. `__init__.py` re-exports it from `_deidentify.py`, like `pydicom.dcmread`. (2026-11-20)
- Changes `ds` in place. A caller who wants the original copies it first with `copy.deepcopy(ds)`. (2026-11-20)

**The report**
- Returns a report dict, not the Dataset. (2026-11-20)
- Keyed by action code, each mapping to a list of `{"path", "tag", "keyword"}` entries. `report["X"]` is what was removed. (2026-12-03)
- Never holds values, original or replacement, so it is safe to log. (2026-11-20)
- Lists only elements Shrub acted on: Table E.1-1 rows, wildcard rows and private tags. (2026-11-20)
- A D (dummy) Sequence gets one entry for itself and one for every element inside it, each with its own path. (2026-12-03)

**Defaults**
- v0 applies the Basic Profile + Retain Safe Private + Retain UIDs. The Conformance Statement must name both Options. (2026-12-03)
- Retain Safe Private is on by default, so research data in private tags isn't silently lost. (2026-12-01)
- Only Table E.3.10-1 counts as safe. Every other private element is removed. (2026-12-01)
- A Private Creator is kept only if an element in its block survives in the same Dataset or Item, because orphan creators leak which vendor touched the file. (2026-12-03)
- Retain UIDs is on by default. 53 of 55 U (new UID) rows become K (keep). UID (0040,A124) and Digital Signature UID (0400,0100) stay U and get a new UID from a map that lasts one `deidentify` call. (2026-12-03)

**Applying actions**
- Shrub has its own walker, not `Dataset.walk`, because the report needs each element's path. (2026-11-20)
- Every action goes through `ActionCode.apply`. `apply` returns `False` when the walker must not recurse. (2026-12-03)
- An active Option's code beats the Basic Profile code. Otherwise a conditional code resolves to `chain[0]`, the most protective. (2026-12-03)
- The three wildcard rows (Curve Data, Overlay Data, Overlay Comments) are applied in v0. (2026-12-03)

**Sequences**
- K (keep), C (clean), or not in Table E.1-1: recurse, and each element inside gets its own lookup. (2026-11-20)
- X (remove): delete the Sequence. Z (empty): replace it with a Sequence with no Items. (2026-11-20)
- D (dummy): every public element inside, at every depth, gets a dummy value, with no per-tag lookup. This is Shrub's reading of §E.1.1 and goes in the Conformance Statement. (2026-11-20)
- Private elements inside a D (dummy) Sequence are removed, safe-listed or not, with their Private Creators. The safe list judges elements alone, and D says the Sequence's contents are identifying together. (2026-12-11)

**Scope and edition**
- v0 is the minimal path to the canary test: `basic_profile.json` in, no canary value survives. Everything else waits until it passes. (2026-12-03)
- Shrub moved to DICOM 2026e. (2026-12-11)

### Parked
- Where configuration lives. Leaning toward module-level `shrub.config(...)` over a `Shrub` class. Option naming waits on this. (2026-11-20)

Until the v0 canary test passes (2026-12-03):
- Lookup speed: dict lookups in `tags.py` instead of scanning every tag.
- Dummy values for UI and numeric VRs.
- Choosing conditional codes by IOD Type. See FEATURES.md, "Conditional codes".
- Trusting SAFE/MIXED declarations in Private Data Element Characteristics Sequence (0008,0300).
- User-supplied safe lists.

### Open
- What state `ds` is left in if `deidentify` raises partway through.
- Where the UID map lives across calls. Depends on configuration.
- How kept private elements appear in the report.
- File Meta (group 0002) and DICOMDIR.
- Whether `__init__.py` re-exports `__dicom_version__`.
