from typing import TypedDict
import pandas as pd


class InspectionState(TypedDict):
    df: pd.DataFrame
    llm_output: dict
    manager_email: str
    result: str
