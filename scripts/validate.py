#!/usr/bin/env python3
"""Repository integrity validator for the Mosquera genealogy repository.

Checks:
1. data/mosquera.json syntax, unique IDs, and internal referential integrity.
2. data/mosquera.ged GEDCOM 5.5.1 UTF-8 structure and symmetric FAMC/FAMS <-> HUSB/WIFE/CHIL links.
3. Individual/family count parity between JSON and GEDCOM.
4. data/censos.csv UTF-8 CSV structure.
5. All local file links and #anchors across all four bilingual Markdown pairs.
6. Bilingual structural parity, valid GeoJSON blocks, and balanced Mermaid quotes.
7. Local HTML asset references inside docs/*.html.
"""

from __future__ import annotations

import csv
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

BILINGUAL_PAIRS = [
    (Path("README.md"), Path("README.en.md")),
    (Path("FAQ.md"), Path("FAQ.en.md")),
    (Path("tree/mosquera-tree_es.md"), Path("tree/mosquera-tree_en.md")),
    (Path("docs/evidencias/README.md"), Path("docs/evidencias/README.en.md")),
]


def gh_slug(heading: str) -> str:
    """Approximate GitHub's github-slugger heading anchor algorithm."""
    text = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", heading)
    text = re.sub(r"[`*_~]", "", text)
    text = text.strip().lower()
    out: list[str] = []
    for ch in text:
        cat = unicodedata.category(ch)
        if ch in (" ", "-") or cat.startswith(("L", "N")):
            out.append(ch)
    return "".join(out).replace(" ", "-")


def extract_headings(path: Path) -> tuple[list[str], set[str]]:
    raw_headings: list[str] = []
    slugs: set[str] = set()
    counts: dict[str, int] = {}
    in_code = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = re.match(r"^#{1,6}\s+(.*)$", line)
        if m:
            raw_headings.append(m.group(1))
            base = gh_slug(m.group(1))
            idx = counts.get(base, 0)
            counts[base] = idx + 1
            slugs.add(base if idx == 0 else f"{base}-{idx}")
    return raw_headings, slugs


def validate_json(errors: list[str]) -> tuple[int, int]:
    path = ROOT / "data/mosquera.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"data/mosquera.json: invalid JSON ({exc})")
        return 0, 0

    individuals = data.get("individuals", [])
    families = data.get("families", [])

    indi_ids: set[str] = set()
    for ind in individuals:
        iid = ind.get("id")
        if not iid:
            errors.append("data/mosquera.json: individual missing 'id'")
        elif iid in indi_ids:
            errors.append(f"data/mosquera.json: duplicate individual id '{iid}'")
        else:
            indi_ids.add(iid)

    fam_ids: set[str] = set()
    for fam in families:
        fid = fam.get("id")
        if not fid:
            errors.append("data/mosquera.json: family missing 'id'")
            continue
        if fid in fam_ids:
            errors.append(f"data/mosquera.json: duplicate family id '{fid}'")
        fam_ids.add(fid)

        husb = fam.get("husband")
        wife = fam.get("wife")
        if husb and husb not in indi_ids:
            errors.append(f"data/mosquera.json: family {fid} references unknown husband '{husb}'")
        if wife and wife not in indi_ids:
            errors.append(f"data/mosquera.json: family {fid} references unknown wife '{wife}'")
        if husb and wife and husb == wife:
            errors.append(f"data/mosquera.json: family {fid} has identical husband and wife '{husb}'")

        seen_children: set[str] = set()
        for cid in fam.get("children", []):
            if cid not in indi_ids:
                errors.append(f"data/mosquera.json: family {fid} references unknown child '{cid}'")
            if cid in seen_children:
                errors.append(f"data/mosquera.json: family {fid} lists duplicate child '{cid}'")
            seen_children.add(cid)

    return len(individuals), len(families)


def validate_gedcom(errors: list[str]) -> tuple[int, int]:
    path = ROOT / "data/mosquera.ged"
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        errors.append("data/mosquera.ged: unexpected UTF-8 BOM")
    try:
        lines = raw.decode("utf-8").splitlines()
    except UnicodeDecodeError as exc:
        errors.append(f"data/mosquera.ged: invalid UTF-8 ({exc})")
        return 0, 0

    if not lines or lines[0].strip() != "0 HEAD":
        errors.append("data/mosquera.ged: missing '0 HEAD' on first line")
    if not lines or lines[-1].strip() != "0 TRLR":
        errors.append("data/mosquera.ged: missing '0 TRLR' on last line")
    if "1 CHAR UTF-8" not in lines[:20]:
        errors.append("data/mosquera.ged: missing '1 CHAR UTF-8' in header")
    if "2 VERS 5.5.1" not in lines[:20]:
        errors.append("data/mosquera.ged: missing '2 VERS 5.5.1' in header")

    indis: dict[str, dict[str, set[str]]] = {}
    fams: dict[str, dict[str, set[str]]] = {}
    cur_type: str | None = None
    cur_id: str | None = None
    inline_note_level: int | None = None

    for lineno, line in enumerate(lines, 1):
        # GEDCOM 5.5.1, p. 37. Inline notes only allow CONC and CONT.
        # Standalone level-0 NOTE records can have their own citations.
        tag_match = re.match(r"^(\d+) (\S+)", line)
        if tag_match:
            level, tag = int(tag_match[1]), tag_match[2]
            if inline_note_level is not None:
                if level <= inline_note_level:
                    inline_note_level = None
                elif level != inline_note_level + 1 or tag not in {"CONC", "CONT"}:
                    errors.append(f"data/mosquera.ged:{lineno}: invalid {tag} under inline NOTE")
            if level > 0 and tag == "NOTE":
                inline_note_level = level

        m_indi = re.match(r"^0 (@[^@]+@) INDI$", line)
        m_fam = re.match(r"^0 (@[^@]+@) FAM$", line)
        if m_indi:
            cur_type, cur_id = "INDI", m_indi.group(1)
            if cur_id in indis:
                errors.append(f"data/mosquera.ged:{lineno}: duplicate INDI {cur_id}")
            indis[cur_id] = {"FAMC": set(), "FAMS": set()}
        elif m_fam:
            cur_type, cur_id = "FAM", m_fam.group(1)
            if cur_id in fams:
                errors.append(f"data/mosquera.ged:{lineno}: duplicate FAM {cur_id}")
            fams[cur_id] = {"SPOUSE": set(), "CHIL": set()}
        elif line.startswith("0 "):
            cur_type, cur_id = None, None
        elif cur_type == "INDI" and cur_id:
            m_rel = re.match(r"^1 (FAMC|FAMS) (@[^@]+@)$", line)
            if m_rel:
                indis[cur_id][m_rel.group(1)].add(m_rel.group(2))
        elif cur_type == "FAM" and cur_id:
            m_sp = re.match(r"^1 (HUSB|WIFE) (@[^@]+@)$", line)
            m_ch = re.match(r"^1 CHIL (@[^@]+@)$", line)
            if m_sp:
                fams[cur_id]["SPOUSE"].add(m_sp.group(2))
            elif m_ch:
                fams[cur_id]["CHIL"].add(m_ch.group(1))

    # Symmetric reference checks
    for iid, rels in indis.items():
        for fid in rels["FAMC"]:
            if fid not in fams:
                errors.append(f"data/mosquera.ged: INDI {iid} FAMC references missing FAM {fid}")
            elif iid not in fams[fid]["CHIL"]:
                errors.append(f"data/mosquera.ged: asymmetric FAMC: {iid} -> {fid} (missing CHIL)")
        for fid in rels["FAMS"]:
            if fid not in fams:
                errors.append(f"data/mosquera.ged: INDI {iid} FAMS references missing FAM {fid}")
            elif iid not in fams[fid]["SPOUSE"]:
                errors.append(f"data/mosquera.ged: asymmetric FAMS: {iid} -> {fid} (missing HUSB/WIFE)")

    for fid, rels in fams.items():
        for iid in rels["SPOUSE"]:
            if iid not in indis:
                errors.append(f"data/mosquera.ged: FAM {fid} HUSB/WIFE references missing INDI {iid}")
            elif fid not in indis[iid]["FAMS"]:
                errors.append(f"data/mosquera.ged: asymmetric HUSB/WIFE: {fid} -> {iid} (missing FAMS)")
        for iid in rels["CHIL"]:
            if iid not in indis:
                errors.append(f"data/mosquera.ged: FAM {fid} CHIL references missing INDI {iid}")
            elif fid not in indis[iid]["FAMC"]:
                errors.append(f"data/mosquera.ged: asymmetric CHIL: {fid} -> {iid} (missing FAMC)")

    return len(indis), len(fams)


def validate_csv(errors: list[str]) -> int:
    path = ROOT / "data/censos.csv"
    with path.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.reader(fh))
    if len(rows) < 2:
        errors.append("data/censos.csv: expected header and data rows")
        return 0
    width = len(rows[0])
    for idx, row in enumerate(rows[1:], 2):
        if len(row) != width:
            errors.append(f"data/censos.csv:{idx}: expected {width} columns, got {len(row)}")
    return len(rows) - 1


def validate_markdown(errors: list[str]) -> None:
    slug_cache: dict[Path, set[str]] = {}

    def get_slugs(file_path: Path) -> set[str]:
        resolved = file_path.resolve()
        if resolved not in slug_cache:
            _, slug_cache[resolved] = extract_headings(resolved)
        return slug_cache[resolved]

    for es_rel, en_rel in BILINGUAL_PAIRS:
        es_path = ROOT / es_rel
        en_path = ROOT / en_rel
        for p in (es_path, en_path):
            if not p.exists():
                errors.append(f"Missing bilingual file: {p.relative_to(ROOT)}")
                continue
            text = p.read_text(encoding="utf-8")
            # Strip fenced code blocks before scanning Markdown links
            stripped = re.sub(r"```.*?```", "", text, flags=re.S)
            for label, target in re.findall(r"\[([^\]]+)\]\(([^)]+)\)", stripped):
                if target.startswith(("http://", "https://", "mailto:")):
                    continue
                if target.startswith("#"):
                    tgt_file, anchor = p, target[1:]
                elif "#" in target:
                    rel, anchor = target.split("#", 1)
                    tgt_file = (p.parent / rel).resolve()
                else:
                    tgt_file, anchor = (p.parent / target).resolve(), None
                if not tgt_file.exists():
                    errors.append(f"{p.relative_to(ROOT)}: broken link [{label}]({target}) -> file not found")
                    continue
                if anchor is not None and tgt_file.suffix.lower() == ".md":
                    if anchor not in get_slugs(tgt_file):
                        errors.append(f"{p.relative_to(ROOT)}: broken anchor [{label}]({target})")

        if es_path.exists() and en_path.exists():
            es_headings, _ = extract_headings(es_path)
            en_headings, _ = extract_headings(en_path)
            if len(es_headings) != len(en_headings):
                errors.append(
                    f"Heading count mismatch between {es_rel} ({len(es_headings)}) "
                    f"and {en_rel} ({len(en_headings)})"
                )

    # README-specific GeoJSON & Mermaid checks
    geo_counts: dict[str, list[int]] = {}
    mermaid_counts: dict[str, int] = {}
    for rel in (Path("README.md"), Path("README.en.md")):
        text = (ROOT / rel).read_text(encoding="utf-8")
        geos = re.findall(r"```geojson\n(.*?)\n```", text, re.S)
        counts: list[int] = []
        for idx, gb in enumerate(geos, 1):
            try:
                obj = json.loads(gb)
            except Exception as exc:
                errors.append(f"{rel}: invalid GeoJSON block #{idx} ({exc})")
                continue
            if obj.get("type") != "FeatureCollection":
                errors.append(f"{rel}: GeoJSON block #{idx} is not a FeatureCollection")
            counts.append(len(obj.get("features", [])))
        geo_counts[str(rel)] = counts

        mermaids = re.findall(r"```mermaid\n(.*?)\n```", text, re.S)
        mermaid_counts[str(rel)] = len(mermaids)
        for idx, mb in enumerate(mermaids, 1):
            for ln_no, ln in enumerate(mb.splitlines(), 1):
                if ln.count('"') % 2 != 0:
                    errors.append(f"{rel}: Mermaid block #{idx} line {ln_no} has unbalanced quotes")

    if geo_counts.get("README.md") != geo_counts.get("README.en.md"):
        errors.append(f"GeoJSON feature count mismatch: {geo_counts}")
    if mermaid_counts.get("README.md") != mermaid_counts.get("README.en.md"):
        errors.append(f"Mermaid block count mismatch: {mermaid_counts}")


def validate_html(errors: list[str]) -> int:
    html_files = sorted((ROOT / "docs").glob("*.html"))
    for html_path in html_files:
        text = html_path.read_text(encoding="utf-8")
        for attr, val in re.findall(r'\b(src|href)="([^"]+)"', text):
            if val.startswith(("http://", "https://", "mailto:", "#", "data:")):
                continue
            clean = val.split("#", 1)[0].split("?", 1)[0]
            if not clean:
                continue
            tgt = (html_path.parent / clean).resolve()
            if not tgt.exists():
                errors.append(f"{html_path.relative_to(ROOT)}: broken {attr}=\"{val}\"")
    return len(html_files)


def main() -> int:
    errors: list[str] = []

    json_indis, json_fams = validate_json(errors)
    ged_indis, ged_fams = validate_gedcom(errors)
    if (json_indis, json_fams) != (ged_indis, ged_fams):
        errors.append(
            f"JSON/GEDCOM count mismatch: JSON=({json_indis} indis, {json_fams} fams) "
            f"vs GEDCOM=({ged_indis} indis, {ged_fams} fams)"
        )

    csv_rows = validate_csv(errors)
    validate_markdown(errors)
    html_count = validate_html(errors)

    if errors:
        print(f"VALIDATION FAILED ({len(errors)} error(s)):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(
        "VALIDATION PASSED: "
        f"{json_indis} individuals, {json_fams} families (JSON & GEDCOM symmetric), "
        f"{csv_rows} census rows, 4 bilingual Markdown pairs, {html_count} HTML pages."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
