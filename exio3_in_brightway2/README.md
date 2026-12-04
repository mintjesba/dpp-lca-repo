# exio3_in_brightway2

Import of EXIOBASE 3 hybrid v3.3.18 (2011; [doi:10.5281/zenodo.10148587](https://doi.org/10.5281/zenodo.10148587)) into Brightway 2.

Run in the `dpp-lca` environment (see the main README):

```bash
python exio3_in_brightway2/bw_exiobase_import.py
```

The script:

1. creates or opens the Brightway project `exiobase_in_bw` and installs `biosphere3` and the default LCIA methods with `bw2setup()`;
2. downloads the EXIOBASE 3 hybrid product-by-product table, principal production and emission extensions from Zenodo;
3. links the EXIOBASE emissions to `biosphere3` flows with `biosphere3_EXIO.xlsx`;
4. writes the database `EXIO3H` with the Brightway IO table backend.

The downloaded and intermediate tables are cached in `saved_data/` (about 1 GB, not tracked by git), so later runs do not download them again.

*Important note:* the environmental extensions are linked to `biosphere3` in a subjective way. For example, aggregated EXIOBASE emissions such as HFCs are split into individual substances using IPCC atmospheric ratios. See `biosphere3_EXIO.xlsx` for the mapping.
