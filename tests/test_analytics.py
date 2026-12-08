from decimal import Decimal as D
from pathlib import Path

import pytest

from src.analytics import above_increase_threshold, cost_change, normalize
from src.rates import load_rates


@pytest.mark.parametrize(
    "old_usage,new_usage,days,new_rate,active",
    [
        ("4", "4", 30, "12", None),
        ("4", "5", 30, "12", "usage"),
        ("4", "4", 30, "14", "rate"),
        ("4", "4", 33, "12", "cycle_length"),
    ],
)
def test_decomposition_components(old_usage, new_usage, days, new_rate, active):
    change = cost_change(normalize(D(old_usage) * 30, 30), normalize(D(new_usage) * days, days), D(12), D(new_rate))
    for effect in ("usage", "rate", "cycle_length"):
        assert (getattr(change, effect) > 0) == (effect == active)
    assert change.usage + change.rate == change.normalized_total
    assert change.normalized_total + change.cycle_length == change.cycle_total


def test_decomposition_closes_with_opposing_effects_and_recurring_decimals():
    change = cost_change(normalize(D("151.37"), 29), normalize(D("172.921"), 31), D("14.9871"), D("11.97"))
    assert change.usage > 0 > change.rate
    tolerance = D("0.000001")
    assert abs(change.usage + change.rate - change.normalized_total) < tolerance
    assert abs(change.normalized_total + change.cycle_length - change.cycle_total) < tolerance


def test_strict_increase_threshold():
    assert not above_increase_threshold(D(4), D("4.60"), 15)
    assert above_increase_threshold(D(4), D("4.60001"), 15)


def test_rate_snapshot_matches_documented_200_kwh_series():
    snapshot = load_rates()
    assert [row.rate_php_per_kwh for row in snapshot.rates] == [
        "12.9508", "13.1734", "13.8161", "14.3496", "14.3345", "14.4833",
        "14.8261", "14.7833", "14.7424", "15.0615", "15.5510",
    ]
    assert all(row.source_url.startswith("https://www.meralco.com.ph/") for row in snapshot.rates)


def test_incomplete_rate_snapshot_is_rejected(tmp_path):
    data_file = tmp_path / "incomplete.csv"
    verified = load_rates()
    source = Path(__file__).parents[1] / "data" / "meralco_200kwh_2026.csv"
    lines = source.read_text().splitlines()
    assert len(lines) == len(verified.rates) + 1
    data_file.write_text("\n".join(lines[:-1]) + "\n")
    with pytest.raises(ValueError, match="one unique row"):
        load_rates(data_file)
