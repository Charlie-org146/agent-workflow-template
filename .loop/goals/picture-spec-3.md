# the picture capability has its own feature page, under principle 8, with its requirements and priority

- Slug: picture-spec-3
- Review: one
- Touches: not declared
- ETA: 410 active minutes (estimate 325m plus a 25% margin, rough)

## Done lines

Frozen. A wrong done line needs a new goal.

1. A new feature page, Pictures, under principle 8 of the template (as you chose in C797 and C824), states the picture rule as its requirements, each marked must, should or later.
2. The page describes what each of the three levels shows, in general words, and names no other repository, no file, no link and no private content; a scan of the page proves it.
3. The package and suite line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## Notes for review

The picture rule (what every picture must do), verbatim from the owner-approved page (C819):

1. Level 1 shows the whole system: its principles as regions, the features inside each, their boundaries, and the data that crosses them.
2. Level 2, one per principle: the features that support it, how each one serves it, and their boundaries.
3. Level 3, one per feature: its problem and success metrics, then its flow, with the parts as boxes, the data named on the arrows and no file or code names. Every requirement sits on the part it governs, grouped (ID, a short label, and the count), coloured functional or non-functional, built or missing (missing drawn red dashed). Each setting appears by name with its value. The flow comes first; the requirements must not drown it.
4. Every requirement's exact text is findable on the picture, in a strip or legend, and a check proves that every ID on the feature's page is on the picture, with none missing and none invented.
5. Short text (a few words a box), colours by kind with a legend, and anything not in the spec drawn grey as context.
6. Each component box carries one short, concrete example where one exists, taken from the spec or the repo's own data and never invented; where none exists, the box shows none. On the template's page this is stated in general words only. (C829)
7. Every picture draws a clear wall around what it is about (the system, the principle or the feature). Things outside it may appear only outside the wall, few and small, and only where they cross it: what comes in and what goes out. (C830)

- Reference pictures are kept outside this repo; the page describes the levels only.
- The page's wording is reviewed wording: it comes to the owner before merge.
- A new spec page docs/wiki/spec-PIC.md with IDs PIC-1 to PIC-7, spec_data.tsv rows and one Home.md row; no principle list changes.
- Replaces picture-spec-2 (its approved promise named PIC-1 to PIC-5; TD3399).
