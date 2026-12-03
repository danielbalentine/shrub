# Entry Points

This file records every public entry point into Shrub, the decisions made about each one, and the questions still open. Decisions come from grilling sessions with the user. Mark a question settled only after the user answers it.

## Public API

`src/shrub/__init__.py` defines the public API. Users should rely only on what it re-exports. Modules with a leading underscore are internal and may change between releases.

| Name | Defined in | Status |
|---|---|---|
| `deidentify` | `src/shrub/_deidentify.py` | Design in progress |

## `deidentify`

### Settled
- **Input:** a `pydicom.Dataset`. The caller reads and writes files with pydicom. A wrapper that takes paths may come later, built on top of this function. (2026-11-20)
- **Import:** `from shrub import deidentify`, then `deidentify(ds)`. The function lives in `src/shrub/_deidentify.py` and `src/shrub/__init__.py` re-exports it, following the same pattern as `pydicom.dcmread` and `pydicom/filereader.py`. (2026-11-20)
- **In place or copy:** always in place, with no `in_place` argument. `deidentify(ds)` changes `ds`. A caller who wants to keep the original copies it first with `copy.deepcopy(ds)`. This replaces an earlier decision for `in_place=False`. (2026-11-20)
- **Return value:** a report on what was de-identified, not the Dataset. (2026-11-20)
- **Report type:** a `dict`. (2026-11-20)
- **Report layout:** keyed by action code. Each key maps to a list of entries, one for each element that action was applied to, and each entry holds the element's `path`, `tag` and `keyword`: `{"X": [{"path": ..., "tag": ..., "keyword": ...}, ...], "D": [...], "Z": [...], "K": [...]}`. What was removed is `report["X"]`. The report is not built around pandas. A user who wants a DataFrame converts it. (2026-12-03)
- **Report never holds values:** it records where each element was, its tag, and the action applied. It never includes original or replacement values, so it is safe to log or share. The old-to-new UID pairing is the re-identification key and stays out of the report. (2026-11-20)
- **Report scope:** it lists only elements Shrub acted on: Table E.1-1 and wildcard rows, and private tags. Public tags outside the table are not listed. A user who wants them reads the modified `ds`. (2026-11-20)

- **Walker:** Shrub has its own recursive walker, not `pydicom.Dataset.walk`, because the report needs each element's nesting path and `walk` doesn't provide one. It snapshots each Dataset's keys before iterating and checks `tag in dataset` before recursing, as `Dataset.walk` does. (2026-11-20)
- **Sequence rules,** from PS3.15 §E.1 and §E.1.1 ("in the case of Sequences, the action is applicable to the Sequence and all of its contents"):
  - `K`, `C`, or SQ not in Table E.1-1: recurse into each item and apply the profile rules, so each tag inside gets its own lookup.
  - `X`: delete the Sequence and everything in it. No recursion.
  - `Z`: replace with a zero-item Sequence. No recursion.
  - `D`: apply `D` to every element in every item, at every depth, with no per-tag lookup. The original values are gone and the structure stays. This is a literal reading. The five SQ tags with Basic Profile `D` are Content Sequence (0040,A730), Flow Identifier Sequence (0034,0001), Graphic Annotation Sequence (0070,0001), Person Identification Code Sequence (0040,1101) and Verifying Observer Sequence (0040,A073). The interpretation belongs in the Conformance Statement (FEATURES.md 1.4). (2026-11-20)
- **Private tags by default:** Retain Safe Private (PS3.15 §E.3.10) is on by default and can be turned off. A bare `deidentify(ds)` therefore applies the Basic Profile plus Retain Safe Private, not the Basic Profile alone. Without the Option, §E.3.10 says "all Private Attributes shall be removed", and the private row of Table E.1-1 is `X`. With it, the row is `C`. The user chose this so that research data in private tags, such as vendor diffusion and PET SUV values, isn't silently lost. How the Option is turned off waits on the parked configuration decision. (2026-12-01)
- **What counts as safe by default:** only Table E.3.10-1 (`_safe_private_dict.py`). Every private element not on that list is removed. The Standard calls the table "a sample list of Private Attributes thought to be safe", and vendors guarantee nothing about it. (2026-12-01)
- **When a Private Creator is kept:** only when at least one element in its block survives in the same Dataset or Item. Otherwise it is removed. §E.3.10 keeps "the Private Creator IDs that are required to fully define the retained Private Attributes". This quote is from the 2026e text, and the 2026d text is not yet checked. Orphan creators are legal under PS3.5 §7.8.1, but they leak which vendor software touched the file. (2026-12-03)
- **v0 scope: minimal path first.** The first version walks `ds`, applies the Basic Profile action and the Sequence rules to tags in `BasicProfileTags`, keeps safe private tags and removes the rest under the Private Creator rule, passes every other tag through, and returns the report dict. Its goal is the canary test: `basic_profile.json` in, no value from `basic_profile.canaries.json` survives. Everything else is parked until that test passes, then taken one item at a time. (2026-12-03)
- **UIDs by default:** Shrub retains UIDs by default. A bare `deidentify(ds)` applies the Retain UIDs Option (PS3.15 §E.3.9), so each of the 55 Basic Profile `U` rows in Table E.1-1 becomes `K`, the value in the Retain UIDs column. The Basic Profile alone replaces UIDs. §E.3.9 of the 2026e text retains them "when it is judged that the risk of gaining access to the original information via the UIDs is small relative to the benefit of retaining them." The default is therefore Basic Profile + Retain Safe Private + Retain UIDs, and the Conformance Statement must name both Options. Whether the report records active Options waits on the parked configuration decision. UID replacement is opt-in and waits on the parked configuration decision. The v0 canary test leaves out canaries on `U` rows for this reason. (2026-12-03)
- **Conditional codes in v0:** a conditional Basic Profile code resolves to the first code in its chain, `chain[0]`. `X/D`, `X/Z`, `X/Z/D` and `X/Z/U*` become `X`, and `Z/D` becomes `Z`. This covers 50 rows of the 2026d Table E.1-1. Choosing by IOD Type stays parked. An active Option's column takes precedence over the Basic Profile code, so under the Retain UIDs default the two `X/Z/U*` rows, Referenced Image Sequence (0008,1140) and Source Image Sequence (0008,2112), are `K` and get recursed into. The user confirmed this precedence rule on 2026-12-03. (2026-12-03)
- **Actions go through `ActionCode`:** `_process` applies every action with `ActionCode.apply`, so each action code is defined once, in `action_codes.py`. Public tags are resolved through `TagList` and applied with `StandardTag.apply`; safe private tags are matched with `SafePrivateTag`. Fixed private-tag actions (`K` for safe, `X` for the rest) are `ActionCode` instances too. The `_walk` callback only finds the action, records it and applies it; all action logic, including `D` on a Sequence, lives in `ActionCode`. `apply` returns `False` when the walker must not recurse (a `D` Sequence). (2026-12-03)

- **`D` Sequences in the report:** one `D` entry for the Sequence itself and one for every element inside it, at every depth, each with its own path. Nested Sequences get an entry too. (2026-12-03)

### Parked
- **Where configuration lives.** The user wants a `config()` step that beginners can skip and still get the Basic Profile. Leaning toward module-level global state (`shrub.config(...)`, then `deidentify(ds)`) over a `Shrub` class instance, because it looks cleaner. Deferred on 2026-11-20. Settling it raises follow-ups: the UID map's lifetime under global state, a reset for tests and long-running processes, and recording the active options in the report. How options are named (Q4: strings, keywords or an enum) waits on this too.

Parked until the v0 canary test passes (2026-12-03):
- `D` inside a `D` Sequence: some VRs have no dummy value yet, such as UI (`VR_NEEDS_SPECIAL_HANDLING` in `vr_values.py`).
- Conditional codes on Sequences (`X/Z`, `X/D`, `X/Z/D`, `X/Z/U*`, 8 SQ tags), and conditional codes in general, since choosing between them needs IOD Type information.
- How wildcard tags such as `50xxxxxx` are matched while walking. Known issue: `WildcardTag.matches` masks the whole group byte, so `60xx` also matches odd (private) groups like 0x6001. Proposed but not settled: check private tags before wildcards, and restrict wildcards to even groups.
- Whether Shrub also trusts SAFE/MIXED declarations inside the instance, in Private Data Element Characteristics Sequence (0008,0300), and follows Deidentification Action (0008,0307) for elements marked identifying (§E.3.10, FEATURES.md 6.3). This depends on resolving Private Creators inside items (FEATURES.md 6.4).
- Whether users can supply their own safe list, for example from a vendor Conformance Statement.

### Open
- What happens to the caller's `ds` if `deidentify` raises partway through a walk, since it is left half de-identified.
- Where the UID map lives, so one input UID always maps to one output UID within a run (action `U`). Only matters when a user turns off the Retain UIDs default. Depends on the parked configuration decision.
- How kept private elements appear in the report. §E.3.10 says retained safe private attributes "shall be described in the Conformance Statement".
- NEMA's "current" PS3.15 was 2026e on 2026-12-01. Shrub is pinned to 2026d. Whether and when to regenerate is undecided.
- File Meta (group 0002) and DICOMDIR. See FEATURES.md sections 15 and 16.
- Whether `__init__.py` also re-exports `__dicom_version__` from `_version.py`, as pydicom does.
