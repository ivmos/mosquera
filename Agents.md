# Agent Instructions

## Bilingual Synchronization (Required)

Both the narrative genealogy tree, the repository README, the FAQ, and the documentary evidence index are maintained in two parallel language editions:

- **Genealogy Tree:**
  - **English:** `tree/mosquera-tree_en.md`
  - **Spanish:** `tree/mosquera-tree_es.md`
- **Repository README:**
  - **Spanish (primary):** `README.md`
  - **English:** `README.en.md`
- **Frequently Asked Questions (FAQ):**
  - **Spanish (primary):** `FAQ.md`
  - **English:** `FAQ.en.md`
- **Documentary Evidence Index:**
  - **Spanish (primary):** `docs/evidencias/README.md`
  - **English:** `docs/evidencias/README.en.md`

**Rule:** Whenever you add, edit, correct, or restructure any content in one language edition of the tree, README, FAQ, or evidence index (new individuals, dates, places, biographical notes, Mermaid diagrams, citations, discrepancy notes, or research next steps), you **MUST** apply the exact same semantic change to its counterpart file in the same update so that all pairs always remain 100% in sync.

## Structured Data Consistency

When genealogical facts (individuals, relationships, dates, places, or sources) are updated in the Markdown tree files, also keep the following repository files consistent:

- `data/mosquera.json` — structured JSON dataset (verify valid JSON and referential integrity of all individual and family IDs).
- `data/mosquera.ged` — GEDCOM 5.5.1 (UTF-8) export (verify all `FAMC`/`FAMS` and `HUSB`/`WIFE`/`CHIL` cross-references are symmetric).
- `README.md` and `README.en.md` — update the top-level summary diagram or highlights if direct-line facts change.

## Verification & Sourcing Standards

- Preserve exact source citations referencing both the PDF page (`PDF p. X`) and the original book/annex page (`Book p. Y` / `Libro p. Y`, `Anexo p. Z`) of `docs/mosquera.pdf`.
- Clearly distinguish primary manuscript/registry facts from secondary published genealogies or online databases (such as Carlos de la Peña Vidal's *«A liñaxe dos Toubes»*, Geneanet `seixalbo`, or Galician obituary archives).
- When original manuscript scans or official records conflict with secondary summaries, keep both facts documented transparently in the verification/discrepancy section of both language editions.
