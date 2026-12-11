# Safe-word bank: report

## Files
- safe_words.csv: 553 words in 13 categories (anatomy 161, mr_sequence 102, technique 66, ct_term 50, others smaller).
- needs_review.csv: 82 words.
- rejected.csv: 30 words.
- diagnostic_terms.csv: 47 words. Added as a sixth file so diagnostic terms are listed, not dropped.
- name_hits.csv: 118 bank words that are also 2010 Census surnames, with counts. Added so the name threshold can be tightened.
- tag_assessment.md: 14 realistic, 58 maybe, 69 not realistic.

## Sources
- DICOM PS3.16 Annex L (Body Part Examined terms), CID 4, 12, 13, 29, 4021, 7140; PS3.3 C.7.3, C.8.3, C.8.16, C.8.16.2 (current edition).
- Siemens Healthineers cross-vendor MR acronym chart; UCSD cross-vendor lexicon.
- AAPM CT Lexicon v2.0.
- BIDS MRI suffixes.
- ACR Glossary of MRI Terms.
- Dartmouth Neuro MRI and Body CT protocol books, for real series-name wording (AX, SAG, GAD, CTA, NEPHROGRAPHIC).
- Name checks: 2010 Census surnames, 1990 Census first names.

Every bank word was checked by script to appear in its cited source text. Ten words are plurals or joined forms of a sourced word (RIBS, ASIRV, MINIP).

## Judgment calls
- A word goes to needs_review if it is a Census surname held by 10,000 or more people, or a 1990 first name. This moved HEAD, BRAIN, POST, BONE, BRAVO, ECHO and PA out of the bank. Lower-count surnames (FLAIR 294, CHEST 222) stay in the bank and are listed in name_hits.csv.
- Single letters (L, R, W, C) go to review because they could be initials.
- Eponyms are rejected, including DIXON and DOPPLER, even though both are common in protocols.
- Sex-specific anatomy, pregnancy, age-group words and disease-specific PET tracers count as diagnostic or sensitive.
- Common words with no source I could fetch (TRA, MOCO, FDG, SUV, NC, KEV) are in needs_review with that reason.
- Contrast agents are generic names only. Brand names had no fetched source.

## Not found
- RadLex Playbook needs a login or LOINC download, so I did not use it.
- The ABR acronym list and SSA first-name data blocked the download.
- No source for numeric tokens (5MM, B1000, 6X). A fixed bank cannot cover these. Whether to allow patterns is a design question for you.
- Waveform lead names, RT algorithm names and TG-263 structure names, which the realistic non-imaging tags need, are not in this bank.
