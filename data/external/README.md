# External data

Files in this folder are not tracked by git. Only the CAML matching (`caml_naics_matching/caml_top5_naics.py`) needs a file here; the LCA calculations (SI4) do not.

| File | Source |
|---|---|
| `2017_NAICS_Index_File.xlsx` | US Census Bureau, NAICS 2017 index file: https://www.census.gov/naics/2017NAICS/2017_NAICS_Index_File.xlsx |

Downloaded at run time, not stored here:

- EXIOBASE 3 hybrid v3.3.18 ([doi:10.5281/zenodo.10148587](https://doi.org/10.5281/zenodo.10148587)), by SI4 and `exio3_in_brightway2/bw_exiobase_import.py`.
- US EPA supply chain emission factors v1.2, by CAML (to attach BEA codes to NAICS codes).

ecoinvent 3.10 cut-off (licence required) is imported directly into Brightway.
