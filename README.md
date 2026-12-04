# Requirements to leverage digital product passports for automated environmental impact assessments — code and data

This repository contains the data, code and results for:

> Mintjes, B., Li, C., Hischier, R., Bouman, E. A., Booto, G. K., Muller, S., Cunha, S., Moran, D. D., Merciai, S., Tukker, A., & Mogollón, J. M. (2026). *Requirements to leverage digital product passports for automated environmental impact assessments.* Journal of Industrial Ecology (submitted).

It implements a proof of concept in which life cycle inventory (LCI) data stored in Digital Product Passport (DPP) entries is linked to a background table (EXIOBASE 3 hybrid) to calculate the cradle-to-gate climate change impact of a single-crystalline silicon PV panel automatically.

## Repository structure

```
.
├── README.md
├── LICENSE                    MIT licence (code); data and results are CC BY 4.0, see Licence
├── CITATION.cff               citation metadata (GitHub "Cite this repository")
├── .zenodo.json               metadata for the Zenodo archive
├── environment.yml            conda environment for the LCA calculations (dpp-lca)
├── si/                        supplementary information of the article
│   ├── SI1 - DPP LCI information.xlsx                    simulated DPP entries (from IEA PVPS Task 12)
│   ├── SI2 - conversions used.xlsx                       mappings to EXIOBASE 3 hybrid, ecoinvent and biosphere3
│   ├── SI3 - LCA Results.xlsx                            deterministic and Monte Carlo results, contribution analysis
│   └── SI4 - Python code for setup and calculations.py   main calculation script
├── scripts/                   analyses run after SI4: contribution analysis, figures, R3 checks, CAML route
├── caml_naics_matching/       CAML matching of LCI input descriptions to NAICS codes (own environment)
├── exio3_in_brightway2/       import of EXIOBASE 3 hybrid into Brightway 2
├── data/
│   ├── owid_grid_mix.csv                           2011 electricity generation by source, for the grid mixes
│   ├── caml_top5_naics.csv                         CAML's top-5 NAICS codes per input (from caml_naics_matching)
│   ├── naics_to_exio3h.csv                         selected EXIOBASE 3 hybrid product per NAICS code (CAML route)
│   ├── technological_representativeness_scores.xlsx  pedigree scores of the foreground-background links (SI2)
│   └── external/                                   third-party files, not tracked (see its README)
└── results/                   outputs of SI4 and scripts/
```

## Requirements

### Software

Install the environment with [conda](https://docs.conda.io) or [mamba](https://mamba.readthedocs.io):

```bash
conda env create -f environment.yml
conda activate dpp-lca
```

This installs Python 3.11 with the legacy Brightway 2 stack (brightway2 2.4.6: bw2data 3.6.6, bw2calc 1.8.2, bw2io 0.8.12) and Activity Browser 2.11.2. The code uses the Brightway 2 API, so it does not run with Brightway 2.5. The CAML matching uses a separate environment (see `caml_naics_matching/README.md`).

### External data

These datasets are not included in this repository:

| Data | Version | Source | Licence |
|---|---|---|---|
| EXIOBASE 3 hybrid | v3.3.18 (2011) | [doi:10.5281/zenodo.10148587](https://doi.org/10.5281/zenodo.10148587), downloaded by `exio3_in_brightway2/bw_exiobase_import.py` | CC BY 4.0 |
| ecoinvent | 3.10, cut-off | [ecoinvent.org](https://ecoinvent.org) (licence required) | proprietary |
| LCIA methods: EF v3.1 and IPCC 2013 (climate change, GWP100) | ecoinvent 3.9 LCIA implementation | installed by `bw2setup()` in bw2io 0.8.12 | |
| IEA PVPS Task 12 LCI data (source of SI1) | Frischknecht et al. (2020) | [doi:10.2172/1561526](https://doi.org/10.2172/1561526) | see report |
| NAICS index and NAICS–EXIOBASE concordance (CAML route) | NAICS 2017 | see `data/external/README.md` | |

## Reproducing the results

### 1. Set up the Brightway projects

1. **EXIOBASE 3 hybrid (`exiobase_in_bw`).** Run `python exio3_in_brightway2/bw_exiobase_import.py` in the `dpp-lca` environment. It creates the Brightway project `exiobase_in_bw`, installs `biosphere3` and the LCIA methods with `bw2setup()`, downloads EXIOBASE 3 hybrid v3.3.18 from Zenodo and writes it as database `EXIO3H`. EXIOBASE emissions are linked to `biosphere3` with `exio3_in_brightway2/biosphere3_EXIO.xlsx`. Downloaded and intermediate tables are cached in `exio3_in_brightway2/saved_data/` (about 1 GB).
2. **ecoinvent (`dpp_lca_ecoinvent`).** Import ecoinvent 3.10 cut-off with a valid licence into a Brightway project called `dpp_lca_ecoinvent` (database name `ecoinvent-3.10-cutoff`), for example with Activity Browser, and make sure the method `("EF v3.1", "climate change", "global warming potential (GWP100)")` is installed.

### 2. Run the calculations (SI4)

```bash
conda activate dpp-lca
python "si/SI4 - Python code for setup and calculations.py"
```

The script can also be run cell by cell (`# %%`) in VS Code, Spyder or Jupyter. File paths are resolved relative to the script. It copies `exiobase_in_bw` to a new project `dpp_lca`, builds the DPP and conversion databases from SI1 and SI2, and calculates all cases (R1–R5), the Monte Carlo runs (100 per case) and the contribution analysis. It writes `results/results.csv`, `scores.csv`, `grid_mix.csv`, `contributions.csv`, `monte_carlo_runs.csv` and `monte_carlo_summary.csv`, and rewrites `si/SI3 - LCA Results.xlsx`.

### 3. Figures and further analyses

Run from the repository root in the `dpp-lca` environment, after SI4:

| Script | Output | Used for |
|---|---|---|
| `scripts/plot_results_figure.py` | `results/figure_1_results.png/.pdf` | Figure 4 of the article |
| `scripts/plot_monte_carlo_figure_relative.py` | `results/figure_monte_carlo_relative.png/.pdf`, `monte_carlo_statistics.csv` | Figure 5 of the article |
| `scripts/plot_monte_carlo_figure.py` | `results/figure_monte_carlo.png/.pdf`, `monte_carlo_dispersion.csv` | dispersion measures with bootstrap intervals (not in the article) |
| `scripts/contribution_tables.py` | `results/contribution_tables.xlsx` | contribution tables in SI3 |

These scripts use objects from an SI4 session: run SI4 interactively, then paste the script into a new cell.

| Script | Output | Used for |
|---|---|---|
| `scripts/contribution_analysis.py` | `results/contributions.csv` | contribution analysis (also part of SI4) |
| `scripts/bom_contributions.py` | `results/bom_contributions.csv` | R1: BoM contributions per material and region |
| `scripts/capital_goods_ecoinvent.py` | `results/capital_goods_ecoinvent.csv` | R3: capital goods in the ecoinvent case |
| `scripts/foreground_infrastructure_ecoinvent.py` | `results/foreground_infrastructure_ecoinvent.csv` | R3: foreground infrastructure in the ecoinvent case |

### 4. CAML route (R4)

The CAML mappings in SI2 (sheets `caml_top5`, `top1_naics_to_exio3h`, `caml_automated`, `caml_human_in_the_loop`) were produced as follows:

1. `caml_naics_matching/caml_top5_naics.py` matches the LCI input descriptions to NAICS 2017 codes with CAML and writes `data/caml_top5_naics.csv` (see `caml_naics_matching/README.md`).
2. `scripts/naics_exio_candidates.py` lists the EXIOBASE 3 hybrid products that the NAICS–EXIOBASE concordance links to each NAICS code (`results/naics_exio_candidates.csv`).
3. `scripts/draft_naics_exio_table.py` drafts rows of `data/naics_to_exio3h.csv`. Where the concordance gives several products, one was chosen by hand; the reason is recorded in the `rule` and `note` columns.

## Licence

- Code: MIT licence (see `LICENSE`).
- Data, supplementary information and results (`si/`, `data/`, `results/`): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Third-party data and software keep their own licences: EXIOBASE 3 hybrid (CC BY 4.0), ecoinvent (proprietary, not included), CAML (Apache 2.0, installed separately).

## Citation

If you use this code or data, please cite the article (see above) and this repository (see `CITATION.cff`, or use "Cite this repository" on GitHub).

## Funding

This research was funded by the CE-RISE project under the Horizon Europe programme, Grant Agreement number 101092281.

## Contact

Berend Mintjes — b.a.mintjes@cml.leidenuniv.nl — Institute of Environmental Sciences (CML), Leiden University
