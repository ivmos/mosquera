# Mosquera Family Tree

Genealogical repository for the **Mosquera** paternal lineage of **Iván Mosquera Paulo**, traced across **10 documented generations** from the 17th century in **San Miguel de Vilar de Rey (Cenlle, Ourense, Galicia)** through **San Ciprián de Las (San Amaro)**, **Santa Eugenia de Eiras (San Amaro)**, **Cuba**, and **La Batundeira / Velle (Ourense)** to the present day.

## Primary Source

- [docs/mosquera.pdf](docs/mosquera.pdf) — *Memorandum de Antecedentes Familiares*, written starting in January 2004 by **Albino Sanjuán Mosquera** (b. 19 Jan 1937, Velle, Ourense), first cousin of **Ramón Mosquera López** (son of his aunt Jesusa Mosquera Vega), including transcriptions and photocopies of 18th–20th century parish and civil registry records from the Archivo Diocesano de Ourense and local civil registries.

## Direct Paternal Lineage (10 Generations)

```mermaid
flowchart TD
    G1["Gen 1 · c. 1660s–bef. 1720<br/><b>Adrián (Pérez) Mosquera</b><br/>m. Isabel García de Retorta<br/><i>Vilar de Rey (Cenlle, Ourense)</i>"]
    G2["Gen 2 · c. 1695–1765<br/><b>Antonio (Pérez) Mosquera García</b><br/>m. 1720 Micaela Sobreira López (1702–1769)<br/><i>Piñeiro, San Ciprián de Las</i>"]
    G3["Gen 3 · c. 1720s–1801<br/><b>Manuel Mosquera Sobreira</b><br/>m. 1761 Francisca González Toubes (d. 1794)<br/><i>Piñeiro, San Ciprián de Las</i>"]
    G4["Gen 4 · c. 1762–aft. 1826<br/><b>Joseph Mosquera González</b><br/>m. 1789 Josefa Fernández González (d. 1818)<br/><i>Piñeiro, San Ciprián de Las</i>"]
    G5["Gen 5 · 1795–c. 1868<br/><b>Ignacio Mosquera Fernández</b><br/>m. María Antonia López Pérez (1791–aft. 1871)<br/><i>Piñeiro → Santa Eugenia de Eiras</i>"]
    G6["Gen 6 · 1823–bef. 1918<br/><b>Gabriel Mosquera López</b><br/>m. Benita Seijo Puga<br/><i>Santa Eugenia de Eiras (San Amaro)</i>"]
    G7["Gen 7 · 1871–1948<br/><b>Jesús Mosquera Seijo</b><br/>m. Catalina Vega Alonso (1885–1963)<br/><i>Eiras → Cuba → La Batundeira (Velle, Ourense)</i>"]
    G8["Gen 8 · 20th c.<br/><b>Antonio Mosquera Vega</b><br/>m. María López López ('Maruja')<br/><i>Cuba / La Batundeira (Velle, Ourense)</i>"]
    G9["Gen 9 · 20th c.<br/><b>Ramón Mosquera López</b><br/>m. [Mother — Paulo]"]
    G10["Gen 10<br/><b>Iván Mosquera Paulo</b>"]

    G1 --> G2 --> G3 --> G4 --> G5 --> G6 --> G7 --> G8 --> G9 --> G10
```

## Repository Contents

| File | Description |
|---|---|
| [tree/mosquera-tree_en.md](tree/mosquera-tree_en.md) | Complete 10-generation genealogy (English) with siblings, collateral branches, Catalina Vega Alonso's documented Xares/Trives ancestry, source citations, and critical verification notes against original parish/civil scans. |
| [tree/mosquera-tree_es.md](tree/mosquera-tree_es.md) | Genealogía completa de 10 generaciones (Español) sincronizada con la versión en inglés. |
| [Agents.md](Agents.md) | Repository instructions ensuring `mosquera-tree_en.md`, `mosquera-tree_es.md`, and structured data files stay synchronized. |
| [data/mosquera.json](data/mosquera.json) | Structured JSON dataset of all documented individuals, family units, events, and source references. |
| [data/mosquera.ged](data/mosquera.ged) | Standard GEDCOM 5.5.1 (UTF-8) file ready to import into Gramps, FamilySearch, Ancestry, Geneanet, or MacFamilyTree. |
| [docs/mosquera.pdf](docs/mosquera.pdf) | Scanned copy of Albino Sanjuán Mosquera's *Memorandum de Antecedentes Familiares* (90 pages). |

## Key Verification Highlights

Cross-checking Albino Sanjuán Mosquera's narrative summaries against his own transcribed records and the original manuscript photocopies in the annexes uncovered several important corrections (all detailed in [tree/mosquera-tree_en.md](tree/mosquera-tree_en.md#source-verification--discrepancy-notes) and [tree/mosquera-tree_es.md](tree/mosquera-tree_es.md#verificación-de-fuentes-y-notas-de-discrepancias)):

- **Compound surname *Pérez Mosquera***: Original 1720 marriage record (Anexo p. 60) and 1779 baptism (Anexo p. 63) show the early family used the compound surname *Pérez Mosquera* before standardizing on *Mosquera*.
- **Bernardo Mosquera's placement**: All parish records (Anexos pp. 61–63) prove Bernardo Mosquera was the **son** of Antonio Mosquera & Micaela Sobreira (brother of Manuel), rather than a brother of Antonio as mistakenly summarized on book p. 168.
- **Joseph Mosquera González**: Married in **1789** and still alive in **1826** (grandson Buenaventura's baptism); book pp. 169 & 181 inadvertently listed 1789 as his death year.
- **Exact dates from original scans**: Antonio Mosquera died **16 Aug 1765** (Anexo p. 58, not 6 Aug); Micaela Sobreira's funeral was **17 Jan 1769** (Anexo p. 59; 1720 on p. 182 was her marriage year); Catalina Vega Alonso was born **6 Dec 1885** (Anexo p. 7, not 13 Dec); Ignacio Mosquera was already deceased by Jan 1871 (Anexo pp. 5–6), pointing to **28 Jul 1868** (age 73) rather than 1878.
