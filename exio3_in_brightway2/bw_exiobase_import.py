# %%
SAVE_LOCALLY = True

# %% import modules
# data handling
import pandas as pd
import numpy as np
import pickle as pkl

# file navigation
from pathlib import Path

# paths relative to this script, so it runs from any working directory
try:
    HERE = Path(__file__).resolve().parent
except NameError:  # interactive cell execution without __file__
    HERE = Path.cwd()
SAVED = HERE / "saved_data"
SAVED.mkdir(exist_ok=True)

# loading bars
from tqdm.auto import tqdm

# LCA
import brightway2 as bw
import bw2data as bd

# %% Set up biosphere
bw.projects.set_current("exiobase_in_bw")

if "biosphere3" not in bw.databases:
    bw.bw2setup()
# %% Load EXIOBASE3 hybrid IO
exio_location = "https://zenodo.org/records/10148587/files"  # EXIOBASE 3 hybrid v3.3.18

try:
    exio3h = pd.read_pickle(SAVED / "exio3h.pkl")  # if saved, load from there
except FileNotFoundError:
    exio_path = f"{exio_location}/MR_HIOT_2011_v3_3_18_by_product_technology.csv"

    exio3h = pd.read_csv(exio_path, index_col=[0, 1, 2, 3, 4], header=[0, 1, 2, 3])
    exio3h = exio3h.droplevel(2)  # drop c.## codes
    exio3h = exio3h.droplevel(2, axis=1)  # drop i.## codes

    exio3h = exio3h.rename_axis(("location", "description", "code", "unit"))
    exio3h = exio3h.rename_axis(("location", "description", "code"), axis=1)

    if SAVE_LOCALLY:
        exio3h.to_pickle(SAVED / "exio3h.pkl")  # save for quicker access later

# %% Load EXIOBASE3 principal production
try:
    exio3h_pp = pd.read_pickle(SAVED / "exio3h_pp.pkl")  # if saved, load from there
except FileNotFoundError:
    exio_pp_path = f"{exio_location}/MR_HIOT_2011_v3_3_18_principal_production.csv"
    exio3h_pp = pd.read_csv(exio_pp_path, index_col=None, header=list(range(8))).T[0]

    if SAVE_LOCALLY:
        exio3h_pp.to_pickle(SAVED / "exio3h_pp.pkl")

# %% Load EXIOBASE emissions
try:
    exio3h_em = pd.read_pickle(SAVED / "exio3h_em.pkl")
except FileNotFoundError:
    exio_ext_path = f"{exio_location}/MR_HIOT_2011_v3_3_18_extensions.xlsx"
    exio3h_em = pd.read_excel(
        exio_ext_path,
        sheet_name="Emiss_act",
        header=list(range(4)),
        index_col=list(range(3)),
    )
    exio3h_em = exio3h_em.rename_axis(("emission", "unit", "compartment"))
    exio3h_em = exio3h_em.droplevel(2, axis=1)
    exio3h_em = exio3h_em.rename_axis(("location", "description", "code"), axis=1)

    if SAVE_LOCALLY:
        exio3h_em.to_pickle(SAVED / "exio3h_em.pkl")

# %% Define database elements
db_name = "EXIO3H"

act_names = exio3h.columns.get_level_values("description")
act_codes = exio3h.columns.get_level_values("code")
locations = exio3h.columns.get_level_values("location")
act_ids = [f"{act_codes[i]} - {locations[i]}" for i in range(len(act_codes))]
act_keys = [(db_name, id_) for id_ in act_ids]

comm_names = exio3h.index.get_level_values("description")
units = exio3h.index.get_level_values("unit")

# %% Set indices to activty IDs
exio3h_pp.index = act_ids
exio3h_em.columns = act_ids

# %% Match emissions to biosphere3 flows
# WARNING: This matching is SUBJECTIVE: EXIO3 emissions like HFCs are disaggregated based on
# IPCC atmospheric ratios. See Excel file for details.
conv = pd.read_excel(HERE / "biosphere3_EXIO.xlsx", header=0)
conv = conv.dropna(subset="EXIO3 emission", axis=0)

ind = exio3h_em.index.to_frame().reset_index(drop=True)

merged = conv.merge(
    ind,
    how="left",
    left_on=["EXIO3 emission", "EXIO3 compartment"],
    right_on=["emission", "compartment"],
)

merged = merged[
    ["code", "conversion factor", "EXIO3 emission", "EXIO3 unit", "EXIO3 compartment"]
].dropna()


def distribute(row):
    ind = tuple(row[["EXIO3 emission", "EXIO3 unit", "EXIO3 compartment"]])
    vec = row["conversion factor"] * exio3h_em.loc[ind]
    return vec


biosphere_flows = merged.apply(distribute, axis=1)
biosphere_flows.index = merged["code"]

# %%
db_name = "EXIO3H"

# %% Build list of products from data.
products = {
    (db_name, act_ids[i]): {
        "name": act_names[i],
        "key": act_keys[i],
        "unit": units[i],
        "location": locations[i],
    }
    for i in range(len(act_ids))
}

# %% Build list of exchanges from data.
try:
    with open(SAVED / "exchanges.pkl", "rb") as handle:
        exchanges = pkl.load(handle)
except FileNotFoundError:

    def get_nonzero_indices(df):
        return list(zip(*df.to_numpy().nonzero()))

    iot_nonzero = get_nonzero_indices(exio3h)
    bs_nonzero = get_nonzero_indices(biosphere_flows)

    technosphere_exchanges = [
        (act_keys[i], act_keys[j], "technosphere", exio3h.iat[i, j])
        for i, j in tqdm(iot_nonzero)
    ]

    production_exchanges = [
        (act_keys[i], act_keys[i], "production", exio3h_pp.iat[i])
        for i in tqdm(range(len(act_ids)))
    ]

    biosphere_exchanges = [
        (
            ("biosphere3", biosphere_flows.index[i]),
            act_keys[j],
            "biosphere",
            biosphere_flows.iat[i, j],
        )
        for i, j in tqdm(bs_nonzero)
    ]
    exchanges = technosphere_exchanges + production_exchanges + biosphere_exchanges
    with open(SAVED / "exio3h_exchanges.pkl", "wb") as handle:
        pkl.dump(exchanges, handle, protocol=pkl.HIGHEST_PROTOCOL)

# %% Write to database and save
exio3 = bd.backends.iotable.IOTableBackend(db_name)
exio3.write(products=products, exchanges=exchanges)
exio3.process()

# %%
