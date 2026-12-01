# Pictures: every picture follows one rule
Principle: 8 Autonomous and human-friendly

*What it is:* The rule every picture of the system follows, at three levels. Each requirement is marked must (the picture is wrong without it), should (wanted; a picture may lack it for a stated reason) or later (named, not asked yet; none is used today).

### Problem

- A picture of the system that shows too much, or too little, can't be read at a glance.
- Pictures drawn in different ways can't be compared, and a requirement can be missing from one without anyone noticing.

### Where it runs

| Level | What the picture shows |
|---|---|
| Level 1, the whole system | The principles as regions, the features inside each, their boundaries, and the data that crosses them. |
| Level 2, one per principle | The features that support the principle, how each one serves it, and their boundaries. |
| Level 3, one per feature | The feature's problem and success metrics first, then its flow: the parts as boxes and the data named on the arrows. Each requirement sits on the part it governs. |

### Functional requirements

- **PIC-1** (New, must) Level 1 shows the whole system: its principles as regions, the features inside each, their boundaries, and the data that crosses them.
- **PIC-2** (New, must) Level 2, one per principle, shows the features that support it, how each one serves it, and their boundaries.
- **PIC-3** (New, must) Level 3, one per feature, shows its problem and success metrics, then its flow, with the parts as boxes, the data named on the arrows and no file or code names. Every requirement sits on the part it governs, grouped as an ID, a short label and a count, coloured functional or non-functional, and built or missing, with missing drawn red and dashed. Each setting appears by name with its value. The flow comes first, and the requirements must not drown it.
- **PIC-4** (New, must) Every requirement's exact text is findable on its picture, in a strip or a legend, and a check proves that every ID on the feature's page is on the picture, with none missing and none invented.
- **PIC-6** (New, should) Each component box carries one short, concrete example where one exists, taken from the spec or the repository's own data and never invented. Where none exists, the box shows none.
- **PIC-7** (New, should) Every picture draws a clear wall around what it is about, the system, the principle or the feature. Things outside it may appear only outside the wall, few and small, and only where they cross it: what comes in and what goes out.

### Non-functional requirements

- **PIC-5** (New, should) Text is short, a few words a box. Colours go by kind, with a legend, and anything not in the spec is drawn grey as context.

### Non-goals

- It doesn't hold the pictures themselves: they are kept outside this page.
- It doesn't decide what a feature requires (each feature's own page does). It decides how a picture shows it.

### Success metrics

| ID | Metric | Target | Today |
|---|---|---|---|
| PIC-1 | Principles, features or boundaries missing from the level 1 picture. | 0 | Not measured yet. |
| PIC-2 | Principles whose level 2 picture is missing or omits a supporting feature. | 0 | Not measured yet. |
| PIC-3 | Features whose level 3 picture breaks the rule, or hides its flow under its requirements. | 0 | Not measured yet. |
| PIC-4 | Requirement IDs on a feature's page that are missing from its picture, or invented on it. | 0 | Not measured yet. |
| PIC-5 | Pictures with text beyond a few words a box, or with no legend. | 0 | Not measured yet. |
| PIC-6 | Boxes with an invented example. | 0 | Not measured yet. |
| PIC-7 | Pictures with no wall, or with outside things drawn beyond where they cross it. | 0 | Not measured yet. |

### Tests

| ID | Test |
|---|---|
| PIC-1 | Every principle and feature appears once on the level 1 picture. |
| PIC-2 | Each level 2 picture lists the features that support its principle. |
| PIC-3 | A level 3 picture shows the flow before the requirements. |
| PIC-3 | A missing requirement is drawn red and dashed. |
| PIC-4 | A check fails when a feature page's ID is missing from, or invented on, its picture. |
| PIC-5 | A picture has a legend for its colours. |
| PIC-6 | A box with no example in the spec shows none. |
| PIC-7 | Things outside the wall appear only where they cross it. |

### Settings

None.

### Reference

None.

### Revisions

- Draft 1, 2026-11-30: the picture rule as seven requirements.
