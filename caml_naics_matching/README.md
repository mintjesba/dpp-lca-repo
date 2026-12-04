# CAML matching of LCI inputs to NAICS codes

`caml_top5_naics.py` matches the LCI input descriptions in SI2 (sheet `manual`) to NAICS 2017 codes with [CAML](https://github.com/amazon-science/carbon-assessment-with-ml) (Balaji et al., 2023), a zero-shot semantic text similarity method. It is adapted from CAML's notebook `caml/generate_ranked_preds.ipynb`: the descriptions and the NAICS index items are embedded with the sentence-transformers model `all-mpnet-base-v2`, ranked by cosine similarity, and the 20 best NAICS index items per description are grouped by NAICS code. The five highest-ranked codes per description are saved.

Inputs excluded from the matching: the PV cell (only used in the single-process case), the four factories (capital goods are excluded) and glass tempering and copper wire drawing (services that are set to zero, see SI2).

## Environment

CAML needs older package versions than the LCA calculations, so it has its own environment:

```bash
conda env create -f caml_naics_matching/environment.yml
conda activate caml
```

The environment installs CAML from GitHub at commit `45b912a` (editable, into `caml_naics_matching/src/`, which is not tracked by git).

## Inputs

- `si/SI2 - conversions used.xlsx`, sheet `manual`: the input descriptions.
- `data/external/2017_NAICS_Index_File.xlsx`: NAICS 2017 index (see `data/external/README.md`). CAML normally downloads this file from census.gov, which can block the request, so the script points CAML to the local copy.
- CAML also downloads the US EPA supply chain emission factors (v1.2) from pasteur.epa.gov at run time, to attach a BEA code to each NAICS code. The sentence-transformers model is downloaded from Hugging Face on first use.

## Run

From the repository root:

```bash
python caml_naics_matching/caml_top5_naics.py
```

A GPU is not needed; on a CPU the script takes a few minutes.

## Output

`data/caml_top5_naics.csv` (not tracked by git): one row per input description and rank (1–5), with the NAICS code, title and index description, BEA code, cosine score and the number of index items (votes) for that code. The result used in the article is stored in SI2, sheet `caml_top5`.

## From NAICS codes to EXIOBASE

The NAICS codes are linked to EXIOBASE 3 hybrid products with the published NAICS 2017–EXIOBASE 3 concordance (SI2, sheet `naics2017_exiobase3p`). Where the concordance gives several products for a NAICS code, one was selected by hand, based only on the NAICS code description. The candidates, the selected product and the reason are in SI2, sheet `top1_naics_to_exio3h`. SI2 sheets `caml_automated` (top-1 code) and `caml_human_in_the_loop` (top-5 codes) apply this table to the LCI inputs.
