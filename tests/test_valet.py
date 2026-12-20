import pandas as pd

from renewal_shock.valet import parse_observations

# Shape copied from a real Valet response; no network needed to run this test.
PAYLOAD = {
    "observations": [
        {"d": "2026-12-17", "V39079": {"v": "2.75"}},
        {"d": "2026-12-16", "V39079": {"v": "2.75"}},
        {"d": "2026-12-15"},  # a date with no value for this series
        {"d": "2026-12-14", "V39079": {"v": "3.00"}},
    ]
}


def test_parse_observations_returns_sorted_floats():
    series = parse_observations(PAYLOAD, "V39079")
    assert list(series.values) == [3.00, 2.75, 2.75]
    assert series.index[0] == pd.Timestamp("2026-12-14")
    assert series.index.is_monotonic_increasing


def test_parse_observations_handles_empty_payload():
    assert parse_observations({}, "V39079").empty
