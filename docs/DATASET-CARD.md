---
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
  - config_name: corporate_power_dossier
    data_files:
      - split: train
        path: data/corporate_power_dossier.parquet
  - config_name: local_record_councils
    data_files:
      - split: train
        path: data/local_record_councils.parquet
  - config_name: federal_electorates
    data_files:
      - split: train
        path: data/federal_electorates.parquet
  - config_name: austender_blowouts
    data_files:
      - split: train
        path: data/austender_blowouts.parquet
  - config_name: aec_contractor_donors
    data_files:
      - split: train
        path: data/aec_contractor_donors.parquet
  - config_name: grantconnect_top_discretionary
    data_files:
      - split: train
        path: data/grantconnect_top_discretionary.parquet
  - config_name: lobbyists_firms
    data_files:
      - split: train
        path: data/lobbyists_firms.parquet
  - config_name: lobbyists_clients
    data_files:
      - split: train
        path: data/lobbyists_clients.parquet
  - config_name: ministerial_diaries_orgs
    data_files:
      - split: train
        path: data/ministerial_diaries_orgs.parquet
  - config_name: pokies_seifa_lgas
    data_files:
      - split: train
        path: data/pokies_seifa_lgas.parquet
  - config_name: ipea_mp_expenses
    data_files:
      - split: train
        path: data/ipea_mp_expenses.parquet
  - config_name: universities_2025
    data_files:
      - split: train
        path: data/universities_2025.parquet
  - config_name: foi_pdfs_secrecy_agencies
    data_files:
      - split: train
        path: data/foi_pdfs_secrecy_agencies.parquet
---

# Public Figures — Australian Civic Registers (`publicfigures.com.au`)

Clean, joined, open-access Parquet mirrors of the flagship Australian public-record registers powering [publicfigures.com.au](https://publicfigures.com.au).

- **Snapshot built:** `2027-01-01T23:47:52+00:00`
- **Registers included:** `13` Parquet tables (`3,415` total rows) spanning corporate tax & emissions, 519 Australian councils, all 150 federal electorates, AusTender contract overruns, AEC political donors, NSW/VIC lobbyists, NSW/QLD Cabinet ministerial diaries, East Coast pokies × SEIFA, IPEA MP expenses, universities, and federal FOI PDF exemption audits.
- **Companion FOI archive:** For the `254,888`-fact Commonwealth FOI table database (`8,369` verified datasets, OAIC 43-year scorecard, ANAO audits), see [`peteowen1/foicommons-au`](https://huggingface.co/datasets/peteowen1/foicommons-au).

## Quick Start (2 lines of Python or DuckDB)

```python
import pandas as pd

corps = pd.read_parquet("hf://datasets/peteowen1/publicfigures-au/data/corporate_power_dossier.parquet")
councils = pd.read_parquet("hf://datasets/peteowen1/publicfigures-au/data/local_record_councils.parquet")
seats = pd.read_parquet("hf://datasets/peteowen1/publicfigures-au/data/federal_electorates.parquet")
```

```sql
-- DuckDB: zero-tax corporations receiving federal grants or AusTender contracts
SELECT name, abn, income_b, tax_m, grants_m, austender_m, aec_aud, registers_n
FROM 'hf://datasets/peteowen1/publicfigures-au/data/corporate_power_dossier.parquet'
WHERE zero_tax = true AND (grants_m > 0 OR austender_m > 0)
ORDER BY (grants_m + austender_m) DESC
LIMIT 20;
```

```python
from datasets import load_dataset

seats = load_dataset("peteowen1/publicfigures-au", "federal_electorates", split="train")
```

## Included Registers

| File | Config | Rows | Description |
| :--- | :--- | ---: | :--- |
| `data/corporate_power_dossier.parquet` | `corporate_power_dossier` | 524 | Follow the Dollar 7-register corporate join (ATO FY24–25 tax × NGER Scope 1/2 carbon × GrantConnect × AusTender × AEC donors × NSW/VIC lobbyists × NSW/QLD Cabinet diaries). ([explorer](https://publicfigures.com.au/companies/)) |
| `data/local_record_councils.parquet` | `local_record_councils` | 519 | My Local Record: 519 Australian Local Government Areas joined across 12 civic registers (ABS SEIFA, hospital ED waits, GP bulk billing, NDIS, DSS CRA/JobSeeker, road trauma, family violence, CER solar/batteries, schools, pokies, NSW DAs). ([explorer](https://publicfigures.com.au/local/)) |
| `data/federal_electorates.parquet` | `federal_electorates` | 150 | All 150 Australian Commonwealth electoral divisions joined across AEC 2025 margins, 2025–26 GrantConnect local grants, IPEA MP expenses, NASA Landsat summer heat/canopy, and DSS Rent Assistance. ([explorer](https://publicfigures.com.au/electorates/)) |
| `data/austender_blowouts.parquet` | `austender_blowouts` | 400 | Top 400 amended Commonwealth AusTender contracts ranked by cost overrun above original contract value. ([explorer](https://publicfigures.com.au/spend/)) |
| `data/aec_contractor_donors.parquet` | `aec_contractor_donors` | 29 | AusTender federal contractors matched canonically to 6-year Australian Electoral Commission (AEC) political donor returns. ([explorer](https://publicfigures.com.au/spend/)) |
| `data/grantconnect_top_discretionary.parquet` | `grantconnect_top_discretionary` | 150 | Largest non-competitive and ad-hoc Commonwealth GrantConnect awards (2025–26) with recipient, agency, program, and selection process. ([explorer](https://publicfigures.com.au/spend/#grants-pork)) |
| `data/lobbyists_firms.parquet` | `lobbyists_firms` | 250 | Registered NSW & VIC third-party lobbying firms with client counts, former government representatives, and linked AEC donations. ([explorer](https://publicfigures.com.au/spend/#lobbyists)) |
| `data/lobbyists_clients.parquet` | `lobbyists_clients` | 300 | Top organisations hiring registered NSW/VIC lobbyists, cross-linked to AEC political donations and NSW/QLD Cabinet ministerial meetings. ([explorer](https://publicfigures.com.au/spend/#lobbyists)) |
| `data/ministerial_diaries_orgs.parquet` | `ministerial_diaries_orgs` | 500 | Top external organisations appearing in NSW & QLD Cabinet Ministerial Diaries (2025–26), matched to verified AEC political donations. ([explorer](https://publicfigures.com.au/spend/#qld-diaries)) |
| `data/pokies_seifa_lgas.parquet` | `pokies_seifa_lgas` | 241 | 241 NSW, QLD, and VIC Local Government Areas combining annual electronic gaming machine (pokies) losses with ABS SEIFA disadvantage deciles. ([explorer](https://publicfigures.com.au/cost/#pokies)) |
| `data/ipea_mp_expenses.parquet` | `ipea_mp_expenses` | 280 | FY 2025–26 Independent Parliamentary Expenses Authority (IPEA) expenditure for 280 federal MPs, Senators, and former Prime Ministers. ([explorer](https://publicfigures.com.au/spend/#mp-expenses)) |
| `data/universities_2025.parquet` | `universities_2025` | 43 | 43 Australian universities joining federal enrolment/international share with ACNC finances and attrition metrics. ([explorer](https://publicfigures.com.au/spend/#universities)) |
| `data/foi_pdfs_secrecy_agencies.parquet` | `foi_pdfs_secrecy_agencies` | 29 | Agency-level statutory exemption audit across 1,720 text-rich federal FOI disclosure PDFs from 29 major Commonwealth agencies (s22, s47C, s47G, s34, s33). ([explorer](https://publicfigures.com.au/foi/#foi-pdfs)) |

## Methodology, Matching Caveats & Known Limits

- **Exact ABN vs. canonical name matching:** Corporate joins between ATO Corporate Tax Transparency (FY 2024–25), NGER emissions, and GrantConnect use **exact 11-digit ABNs**. Joins to AEC political donations, NSW/VIC lobbyist registers, and NSW/QLD ministerial diaries use strict normalised legal-entity matching (`PTY LTD` / trust / corporate suffix stripping) — subsidiary donations under distinct brand names may therefore be *under-counted* rather than over-counted.
- **Derived mirrors of live R2 pipelines:** Source JSON feeds refresh on scheduled GitHub Actions pipelines at `https://data.inthegame.blog/`. This Hugging Face dataset snapshots those screened feeds into typed Apache Parquet for effortless Polars, Pandas, R, and DuckDB analysis.
- **No personal contact details:** Private individual details are excluded; named individuals appear only where they are elected public officials (MPs, Senators, Cabinet Ministers) or public statutory officeholders listed in official parliamentary/electoral registers.

## Source, Rights & Citation

- **Underlying government records:** © Commonwealth of Australia (ABS, ATO, CER/NGER, Finance/AusTender/GrantConnect, AEC, AIHW, DSS, IPEA, OAIC, ACNC) and State of NSW / Victoria / Queensland official public registers, mostly released under CC BY 4.0.
- **Derived Parquet bundle:** Released under **CC BY 4.0** by Public Figures.
- **Citation:** `Pete Owen, Public Figures — Australian Civic Registers, https://huggingface.co/datasets/peteowen1/publicfigures-au & https://publicfigures.com.au, CC BY 4.0.`
