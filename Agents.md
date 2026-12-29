# Agent Instructions

## Bilingual Tree Synchronization (Required)

The narrative genealogy tree is maintained in two parallel language editions:

- **English:** `tree/mosquera-tree_en.md`
- **Spanish:** `tree/mosquera-tree_es.md`

**Rule:** Whenever you add, edit, correct, or restructure any content in one of these files (new individuals, dates, places, biographical notes, Mermaid diagrams, citations, discrepancy notes, or research next steps), you **MUST** apply the exact same semantic change to the other file in the same update so that `tree/mosquera-tree_en.md` and `tree/mosquera-tree_es.md` always remain 100% in sync.

## Structured Data Consistency

When genealogical facts (individuals, relationships, dates, places, or sources) are updated in the Markdown tree files, also keep the following repository files consistent:

- `data/mosquera.json` — structured JSON dataset (verify valid JSON and referential integrity of all individual and family IDs).
- `data/mosquera.ged` — GEDCOM 5.5.1 (UTF-8) export (verify all `FAMC`/`FAMS` and `HUSB`/`WIFE`/`CHIL` cross-references are symmetric).
- `README.md` — update the top-level summary diagram or highlights if direct-line facts change.

## Verification & Sourcing Standards

- Preserve exact source citations referencing both the PDF page (`PDF p. X`) and the original book/annex page (`Book p. Y` / `Libro p. Y`, `Anexo p. Z`) of `docs/mosquera.pdf`.
- When original manuscript scans conflict with secondary summaries, keep both facts documented transparently in the verification/discrepancy section of both language editions.
