# External data

Files in this folder are not tracked by git. Download them to this folder to rerun the CAML route (step 4 in the main README). The LCA calculations (SI4) do not need them.

| File | Used by | Source |
|---|---|---|
| `2017_NAICS_Index_File.xlsx` | `caml_naics_matching/caml_top5_naics.py` | US Census Bureau, NAICS 2017 index file: https://www.census.gov/naics/2017NAICS/2017_NAICS_Index_File.xlsx |
| `naics2017_exiobase3p.csv` | `scripts/naics_exio_candidates.py`, `scripts/draft_naics_exio_table.py` | NAICS 2017 to EXIOBASE 3 (monetary) product concordance, from the EXIOBASE concordance tables on GitHub: TODO add URL. The same table is included in SI2 (sheet `naics2017_exiobase3p`). |

Other files that are downloaded at run time and do not need to be stored here:

- EXIOBASE 3 hybrid v3.3.18 ([doi:10.5281/zenodo.10148587](https://doi.org/10.5281/zenodo.10148587)), including `MR_HIOT_2011_v3_3_18_principal_production.csv`, used by SI4, `exio3_in_brightway2/bw_exiobase_import.py` and `scripts/draft_naics_exio_table.py`.
- US EPA supply chain emission factors v1.2 (used by CAML to attach BEA codes).
- ecoinvent 3.10 cut-off (licence required) is not stored here but imported directly into Brightway.
