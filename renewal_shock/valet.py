"""Small client for the Bank of Canada Valet API.

Docs: https://www.bankofcanada.ca/valet/docs
No API key is needed. Values come back in percent (2.75 means 2.75%).
"""

from __future__ import annotations

import pandas as pd
import requests

BASE_URL = "https://www.bankofcanada.ca/valet"

# Friendly name -> Valet series ID
SERIES = {
    "Policy rate": "V39079",  # target for the overnight rate, daily
    "5-year GoC bond yield": "BD.CDN.5YR.DQ.YLD",  # benchmark yield, daily
    "Posted 5-year mortgage rate": "V80691335",  # chartered banks, weekly
}


def parse_observations(payload: dict, series_id: str) -> pd.Series:
    """Turn a Valet JSON response into a date-indexed Series of floats."""
    dates, values = [], []
    for obs in payload.get("observations", []):
        point = obs.get(series_id)
        if not point or point.get("v") in (None, ""):
            continue  # some dates have no value for a given series
        dates.append(obs["d"])
        values.append(float(point["v"]))
    return pd.Series(values, index=pd.to_datetime(dates), name=series_id).sort_index()


def fetch_series(
    series_id: str, start_date: str | None = None, timeout: float = 20
) -> pd.Series:
    """Download one series. `start_date` is 'YYYY-MM-DD'; omit it for all history."""
    params = {"start_date": start_date} if start_date else {}
    response = requests.get(
        f"{BASE_URL}/observations/{series_id}/json", params=params, timeout=timeout
    )
    response.raise_for_status()
    return parse_observations(response.json(), series_id)


def fetch_rates(start_date: str = "2019-01-01") -> pd.DataFrame:
    """All series in SERIES as one long table: date, series, value (percent)."""
    frames = []
    for name, series_id in SERIES.items():
        series = fetch_series(series_id, start_date)
        frames.append(
            pd.DataFrame({"date": series.index, "series": name, "value": series.values})
        )
    return pd.concat(frames, ignore_index=True)
