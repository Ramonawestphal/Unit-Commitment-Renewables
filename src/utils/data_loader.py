import pandas as pd
from pathlib import Path


def load_input_data():
    """
    Loads demand and generator data from Excel files.

    Returns
    -------
    demand_data : pd.DataFrame
    generators_data : pd.DataFrame
    """
    base_path = Path(__file__).resolve().parents[2]
    data_path = base_path / "data" / "input"

    demand_data = pd.read_excel(data_path / "Realistic Data Demand.xlsx")
    generators_data = pd.read_excel(data_path / "Realistic Data Generators.xlsx")

    return demand_data, generators_data


def extract_parameters(demand_data, generators_data):
    """
    Extracts model parameters from input data.
    """
    T = len(demand_data)
    I = len(generators_data)

    params = {
        "T": T,
        "I": I,
        "c_SU": {i + 1: generators_data.iloc[i, 8] for i in range(I)},
        "c_NL": {i + 1: generators_data.iloc[i, 9] for i in range(I)},
        "c_var": {i + 1: generators_data.iloc[i, 10] for i in range(I)},
        "q": {i + 1: generators_data.iloc[i, 6] for i in range(I)},
        "Q": {i + 1: generators_data.iloc[i, 7] for i in range(I)},
        "L": {i + 1: int(generators_data.iloc[i, 2]) for i in range(I)},
        "l": {i + 1: int(generators_data.iloc[i, 3]) for i in range(I)},
        "U_1": {i + 1: int(generators_data.iloc[i, 4]) for i in range(I)},
        "U_0": {i + 1: int(generators_data.iloc[i, 5]) for i in range(I)},
        "d": {t + 1: demand_data.iloc[t, 1] for t in range(T)},
    }

    return params
