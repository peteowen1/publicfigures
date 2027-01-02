#!/usr/bin/env python3
"""Package Public Figures' open Australian civic registers as Parquet and publish to Hugging Face.

Reads the live screened R2 JSON feeds from https://data.inthegame.blog/, converts each
register cleanly to Apache Parquet, writes a multi-config Hugging Face Dataset Card
(and mirrors it to docs/DATASET-CARD.md), and uploads to `peteowen1/publicfigures-au`.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "tmp" / "hf_publicfigures"
DOCS_CARD = ROOT / "docs" / "DATASET-CARD.md"
R2_BASE = "https://data.inthegame.blog/"
DEFAULT_REPO_ID = "peteowen1/publicfigures-au"
USER_AGENT = "publicfigures-hf-publisher/1.0 (+https://publicfigures.com.au)"


def fetch_json(rel_path: str) -> dict[str, Any]:
    req = urllib.request.Request(R2_BASE + rel_path, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _normalise_value(v: Any) -> Any:
    if isinstance(v, (list, dict)):
        return json.dumps(v, ensure_ascii=False, separators=(",", ":"))
    return v


def rows_to_parquet(rows: list[dict[str, Any]], out_path: Path) -> int:
    """Write a list of dicts to typed Parquet, JSON-encoding nested lists/dicts cleanly."""
    if not rows:
        raise ValueError(f"Refusing to write empty register to {out_path.name}")
    keys: list[str] = []
    seen: set[str] = set()
    for r in rows:
        for k in r.keys():
            if k not in seen:
                seen.add(k)
                keys.append(k)

    # Coerce mixed scalar types cleanly per column
    col_data: dict[str, list[Any]] = {}
    for k in keys:
        vals = [_normalise_value(r.get(k)) for r in rows]
        non_null = [v for v in vals if v is not None]
        types = {type(v) for v in non_null}
        # int + float -> float; anything mixed with str -> str
        if types <= {bool}:
            col_data[k] = vals
        elif types <= {int}:
            col_data[k] = vals
        elif types <= {int, float}:
            col_data[k] = [float(v) if v is not None else None for v in vals]
        else:
            col_data[k] = [str(v) if v is not None else None for v in vals]

    table = pa.table(col_data)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(table, out_path, compression="zstd")
    return table.num_rows


def build_registers(out_dir: Path) -> list[dict[str, Any]]:
    """Fetch live R2 feeds and materialise clean Parquet registers."""
    corp = fetch_json("ausspend/corporate_power_dossier_2026.json")
    local = fetch_json("aushealth/local_wellbeing_dossier_v5.json")
    elect = fetch_json("ausspend/federal_electorates_scorecard_2026.json")
    spend = fetch_json("ausspend/ausspend_index.json")
    grants = fetch_json("ausspend/grantconnect_electorates_2026.json")
    lobby = fetch_json("ausspend/lobbyists_influence_graph_2026.json")
    nsw_d = fetch_json("ausspend/nsw_ministerial_diaries_2026.json")
    qld_d = fetch_json("ausspend/qld_ministerial_diaries_2026.json")
    pokies = fetch_json("ausspend/pokies_seifa_donors_2026.json")
    ipea = fetch_json("ausspend/ipea_mp_expenses.json")
    unis = fetch_json("ausspend/universities_2025.json")
    foi_pdfs = fetch_json("foicommons/foi_pdfs_audit_2026.json")

    diary_orgs: list[dict[str, Any]] = []
    for state_code, src in (("NSW", nsw_d), ("QLD", qld_d)):
        for row in src.get("top_orgs", []):
            diary_orgs.append({"state": state_code, **row})

    specs: list[tuple[str, str, list[dict[str, Any]], str, str]] = [
        (
            "corporate_power_dossier",
            "corporate_power_dossier.parquet",
            corp.get("companies", []),
            "Follow the Dollar 7-register corporate join (ATO FY24–25 tax × NGER Scope 1/2 carbon × GrantConnect × AusTender × AEC donors × NSW/VIC lobbyists × NSW/QLD Cabinet diaries).",
            "https://publicfigures.com.au/companies/",
        ),
        (
            "local_record_councils",
            "local_record_councils.parquet",
            local.get("councils", []),
            "My Local Record: 519 Australian Local Government Areas joined across 12 civic registers (ABS SEIFA, hospital ED waits, GP bulk billing, NDIS, DSS CRA/JobSeeker, road trauma, family violence, CER solar/batteries, schools, pokies, NSW DAs).",
            "https://publicfigures.com.au/local/",
        ),
        (
            "federal_electorates",
            "federal_electorates.parquet",
            elect.get("seats", []),
            "All 150 Australian Commonwealth electoral divisions joined across AEC 2025 margins, 2025–26 GrantConnect local grants, IPEA MP expenses, NASA Landsat summer heat/canopy, and DSS Rent Assistance.",
            "https://publicfigures.com.au/electorates/",
        ),
        (
            "austender_blowouts",
            "austender_blowouts.parquet",
            spend.get("blowouts", []),
            "Top 400 amended Commonwealth AusTender contracts ranked by cost overrun above original contract value.",
            "https://publicfigures.com.au/spend/",
        ),
        (
            "aec_contractor_donors",
            "aec_contractor_donors.parquet",
            (spend.get("aec_crosslink") or {}).get("matches", []),
            "AusTender federal contractors matched canonically to 6-year Australian Electoral Commission (AEC) political donor returns.",
            "https://publicfigures.com.au/spend/",
        ),
        (
            "grantconnect_top_discretionary",
            "grantconnect_top_discretionary.parquet",
            grants.get("top_discretionary_grants", []),
            "Largest non-competitive and ad-hoc Commonwealth GrantConnect awards (2025–26) with recipient, agency, program, and selection process.",
            "https://publicfigures.com.au/spend/#grants-pork",
        ),
        (
            "lobbyists_firms",
            "lobbyists_firms.parquet",
            lobby.get("firms", []),
            "Registered NSW & VIC third-party lobbying firms with client counts, former government representatives, and linked AEC donations.",
            "https://publicfigures.com.au/spend/#lobbyists",
        ),
        (
            "lobbyists_clients",
            "lobbyists_clients.parquet",
            lobby.get("clients", []),
            "Top organisations hiring registered NSW/VIC lobbyists, cross-linked to AEC political donations and NSW/QLD Cabinet ministerial meetings.",
            "https://publicfigures.com.au/spend/#lobbyists",
        ),
        (
            "ministerial_diaries_orgs",
            "ministerial_diaries_orgs.parquet",
            diary_orgs,
            "Top external organisations appearing in NSW & QLD Cabinet Ministerial Diaries (2025–26), matched to verified AEC political donations.",
            "https://publicfigures.com.au/spend/#qld-diaries",
        ),
        (
            "pokies_seifa_lgas",
            "pokies_seifa_lgas.parquet",
            pokies.get("lgas", []),
            "241 NSW, QLD, and VIC Local Government Areas combining annual electronic gaming machine (pokies) losses with ABS SEIFA disadvantage deciles.",
            "https://publicfigures.com.au/cost/#pokies",
        ),
        (
            "ipea_mp_expenses",
            "ipea_mp_expenses.parquet",
            ipea.get("parliamentarians", []),
            "FY 2025–26 Independent Parliamentary Expenses Authority (IPEA) expenditure for 280 federal MPs, Senators, and former Prime Ministers.",
            "https://publicfigures.com.au/spend/#mp-expenses",
        ),
        (
            "universities_2025",
            "universities_2025.parquet",
            unis.get("universities", []),
            "43 Australian universities joining federal enrolment/international share with ACNC finances and attrition metrics.",
            "https://publicfigures.com.au/spend/#universities",
        ),
        (
            "foi_pdfs_secrecy_agencies",
            "foi_pdfs_secrecy_agencies.parquet",
            foi_pdfs.get("agencies", []),
            "Agency-level statutory exemption audit across 1,720 text-rich federal FOI disclosure PDFs from 29 major Commonwealth agencies (s22, s47C, s47G, s34, s33).",
            "https://publicfigures.com.au/foi/#foi-pdfs",
        ),
    ]

    built: list[dict[str, Any]] = []
    for cfg, fname, rows, desc, page_url in specs:
        if not rows:
            print(f"SKIP empty register: {cfg}", file=sys.stderr)
            continue
        p = out_dir / "data" / fname
        n = rows_to_parquet(rows, p)
        built.append(
            {
                "config": cfg,
                "file": f"data/{fname}",
                "path": p,
                "rows": n,
                "bytes": p.stat().st_size,
                "description": desc,
                "page_url": page_url,
            }
        )
    return built


def render_dataset_card(registers: list[dict[str, Any]], repo_id: str, built_at: str) -> str:
    yaml_configs = "\n".join(
        f"  - config_name: {r['config']}\n"
        f"    data_files:\n"
        f"      - split: train\n"
        f"        path: {r['file']}"
        for r in registers
    )
    table_rows = "\n".join(
        f"| `{r['file']}` | `{r['config']}` | {r['rows']:,} | {r['description']} ([explorer]({r['page_url']})) |"
        for r in registers
    )
    total_rows = sum(r["rows"] for r in registers)

    return f"""---
license: cc-by-4.0
language:
  - en
pretty_name: Public Figures — Australian Civic Registers & Cross-Links
tags:
  - australia
  - civic-data
  - public-policy
  - government-spending
  - political-donations
  - lobbyists
  - electorates
  - local-government
  - tabular
  - public-figures
size_categories:
  - 1K<n<10K
configs:
{yaml_configs}
---

# Public Figures — Australian Civic Registers (`publicfigures.com.au`)

Clean, joined, open-access Parquet mirrors of the flagship Australian public-record registers powering [publicfigures.com.au](https://publicfigures.com.au).

- **Snapshot built:** `{built_at}`
- **Registers included:** `{len(registers)}` Parquet tables (`{total_rows:,}` total rows) spanning corporate tax & emissions, 519 Australian councils, all 150 federal electorates, AusTender contract overruns, AEC political donors, NSW/VIC lobbyists, NSW/QLD Cabinet ministerial diaries, East Coast pokies × SEIFA, IPEA MP expenses, universities, and federal FOI PDF exemption audits.
- **Companion FOI archive:** For the `254,888`-fact Commonwealth FOI table database (`8,369` verified datasets, OAIC 43-year scorecard, ANAO audits), see [`peteowen1/foicommons-au`](https://huggingface.co/datasets/peteowen1/foicommons-au).

## Quick Start (2 lines of Python or DuckDB)

```python
import pandas as pd

corps = pd.read_parquet("hf://datasets/{repo_id}/data/corporate_power_dossier.parquet")
councils = pd.read_parquet("hf://datasets/{repo_id}/data/local_record_councils.parquet")
seats = pd.read_parquet("hf://datasets/{repo_id}/data/federal_electorates.parquet")
```

```sql
-- DuckDB: zero-tax corporations receiving federal grants or AusTender contracts
SELECT name, abn, income_b, tax_m, grants_m, austender_m, aec_aud, registers_n
FROM 'hf://datasets/{repo_id}/data/corporate_power_dossier.parquet'
WHERE zero_tax = true AND (grants_m > 0 OR austender_m > 0)
ORDER BY (grants_m + austender_m) DESC
LIMIT 20;
```

```python
from datasets import load_dataset

seats = load_dataset("{repo_id}", "federal_electorates", split="train")
```

## Included Registers

| File | Config | Rows | Description |
| :--- | :--- | ---: | :--- |
{table_rows}

## Methodology, Matching Caveats & Known Limits

- **Exact ABN vs. canonical name matching:** Corporate joins between ATO Corporate Tax Transparency (FY 2024–25), NGER emissions, and GrantConnect use **exact 11-digit ABNs**. Joins to AEC political donations, NSW/VIC lobbyist registers, and NSW/QLD ministerial diaries use strict normalised legal-entity matching (`PTY LTD` / trust / corporate suffix stripping) — subsidiary donations under distinct brand names may therefore be *under-counted* rather than over-counted.
- **Derived mirrors of live R2 pipelines:** Source JSON feeds refresh on scheduled GitHub Actions pipelines at `https://data.inthegame.blog/`. This Hugging Face dataset snapshots those screened feeds into typed Apache Parquet for effortless Polars, Pandas, R, and DuckDB analysis.
- **No personal contact details:** Private individual details are excluded; named individuals appear only where they are elected public officials (MPs, Senators, Cabinet Ministers) or public statutory officeholders listed in official parliamentary/electoral registers.

## Source, Rights & Citation

- **Underlying government records:** © Commonwealth of Australia (ABS, ATO, CER/NGER, Finance/AusTender/GrantConnect, AEC, AIHW, DSS, IPEA, OAIC, ACNC) and State of NSW / Victoria / Queensland official public registers, mostly released under CC BY 4.0.
- **Derived Parquet bundle:** Released under **CC BY 4.0** by Public Figures.
- **Citation:** `Pete Owen, Public Figures — Australian Civic Registers, https://huggingface.co/datasets/{repo_id} & https://publicfigures.com.au, CC BY 4.0.`
"""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Package Public Figures R2 registers to Parquet and publish to Hugging Face")
    ap.add_argument("--repo-id", default=DEFAULT_REPO_ID)
    ap.add_argument("--out-dir", type=Path, default=OUT_DIR)
    ap.add_argument("--write-docs-card", type=Path, default=DOCS_CARD)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    built_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    registers = build_registers(args.out_dir)
    card = render_dataset_card(registers, args.repo_id, built_at)

    if args.write_docs_card:
        args.write_docs_card.parent.mkdir(parents=True, exist_ok=True)
        args.write_docs_card.write_text(card, encoding="utf-8")
        print(f"Wrote Dataset Card -> {args.write_docs_card}")

    manifest_path = args.out_dir / "metadata" / "manifest.json"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_payload = {
        "built_at": built_at,
        "repo_id": args.repo_id,
        "source_base": R2_BASE,
        "registers": [
            {k: v for k, v in r.items() if k != "path"} for r in registers
        ],
    }
    manifest_path.write_text(json.dumps(manifest_payload, indent=2), encoding="utf-8")

    total_kb = sum(r["bytes"] for r in registers) / 1024.0
    print(f"Prepared {len(registers)} Parquet registers ({total_kb:.1f} KB) for hf://datasets/{args.repo_id}")
    for r in registers:
        print(f"  {r['file']} ({r['rows']:,} rows, {r['bytes']:,} B)")

    if args.dry_run:
        return 0

    from huggingface_hub import CommitOperationAdd, HfApi

    api = HfApi()
    api.create_repo(repo_id=args.repo_id, repo_type="dataset", exist_ok=True, private=False)

    ops = [
        CommitOperationAdd(path_in_repo="README.md", path_or_fileobj=card.encode("utf-8")),
        CommitOperationAdd(path_in_repo="metadata/manifest.json", path_or_fileobj=str(manifest_path)),
        *[CommitOperationAdd(path_in_repo=r["file"], path_or_fileobj=str(r["path"])) for r in registers],
    ]
    commit = api.create_commit(
        repo_id=args.repo_id,
        repo_type="dataset",
        operations=ops,
        commit_message=f"Publish Public Figures Australian civic registers ({built_at})",
    )
    print(f"Published -> https://huggingface.co/datasets/{args.repo_id} ({commit.commit_url})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
