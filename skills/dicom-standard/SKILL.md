---
name: dicom-standard
description: Work with the latest edition of the NEMA Dicom Standard (`https://dicom.nema.org/medical/dicom/current/source/docbook/part05/part05.xml`)
disable-model-invocation: false
---

## Files
The Standard is published as DocBook XML, one file per Part, at `https://dicom.nema.org/medical/dicom/current/source/docbook/partNN/partNN.xml`.
- `part15.xml`: security profiles, including Annex E, the de-identification profile.
- `part05.xml`: VRs, value encoding, transfer syntaxes, Sequences and private elements.

Each file is hundreds of KB. Never read a whole file into context. Pull only what you need.

## Where things are in part15.xml
- `sect_E.1`: the Application Level Confidentiality Profile.
- `sect_E.2`: the Basic Profile.
- `sect_E.3`: the Options, one subsection each.
- `table_E.1-1a`: what each action code means. `src/shrub/action_codes.py` implements it.
- `table_E.1-1`: the per-attribute action table, the core data for Shrub.
- `table_E.3.10-1`: the Retain Safe Private list.

Cross-references are `<xref linkend="...">` within a file and `<olink targetdoc="PS3.x" targetptr="...">` across Parts.

## How to read it
1. Look things up by `xml:id`, for example `table[@xml:id='table_E.1-1']`, not by line number.
2. Extract with `xmllint --xpath` or Python `lxml` (run Python with `-I`). Print only the matched text.
3. Before writing a parser, print a table's header row, its first 5 rows and its last 2. Check for `rowspan`, `colspan` and tag ranges like `(50xx,xxxx)`.
4. To find something, grep for the attribute name or tag, then extract the enclosing section.

## Rules
- Table E.1-1 is the source of truth for each attribute. If prose and the table disagree, say so.
- Cite sources in docs and in answers to the user, not in code comments.
- Options change specific rows of the Basic Profile. Read an Option's section and its table column together.
- Don't encode actions from memory. Flag a row you can't find as unverified.
- Data from a table comes from a checked-in script that parses the XML, never hand-transcribed, with the edition recorded.
- Using a profile doesn't replace a de-identification process. Keep that caveat in user-facing docs.
