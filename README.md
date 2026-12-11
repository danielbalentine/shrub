# shrub

<img src="assets/logo.png" alt="shrub logo" height="88">

shrub de-identifies DICOM data by following PS3.15 Annex E of the DICOM Standard, the Basic Application Level Confidentiality Profile.
Its version matches the edition it follows: shrub 2026e implements DICOM 2026e.

> **Not a guarantee of anonymity.** shrub applies the Standard's rules mechanically.
> Review output before release, and check it against the regulations that apply to you.

## Usage

```python
import pydicom
from shrub import deidentify

ds = pydicom.dcmread("in.dcm")
report = deidentify(ds)   # changes ds in place
ds.save_as("out.dcm")
```

`report` is a dict keyed by action code. Each entry gives the element's path, tag and keyword, never its value.

By default shrub applies the Basic Profile with two Options:
- **Retain Safe Private:** private tags on Table E.3.10-1 are kept, and every other private tag is removed.
- **Retain UIDs:** UIDs are kept.

Public tags that Table E.1-1 doesn't list pass through unchanged.

## How Sequences are handled

An action on a Sequence applies to everything inside it, except K (keep), which hands the decision down to each element.

| Sequence action | What happens to its contents | Source |
|---|---|---|
| X (remove) | Deleted with the Sequence. | Standard |
| Z (empty) | Gone. The Sequence is left with no Items. | Standard |
| D (dummy) | Public elements get dummy values. Private elements are removed. | shrub's reading |
| K (keep), C (clean), or not in Table E.1-1 | Each element gets its own lookup. | Standard for K and C |

Some rows have a conditional code. X/Z/D means "remove it, unless the IOD needs it empty or with a dummy value".
shrub always takes the first code, the most protective one.
For example, Institution Code Sequence (0008,0082) is X/Z/D, so shrub removes it.

## Status

v0, in development. The goal is a first end-to-end pass on the test fixtures.
See [FEATURES.md](FEATURES.md) for what's done and [TODO.md](TODO.md) for what's next.
