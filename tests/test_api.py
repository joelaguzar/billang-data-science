import json
from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from src.main import app

DATA = Path(__file__).resolve().parents[1] / "data" / "fixtures"
ANALYZE = "/api/v1/ds/analyze-consumption"


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def payload():
    return json.loads((DATA / "two_periods.json").read_text(encoding="utf-8"))


def test_openapi_health_and_rate_data(client):
    health = client.get("/api/v1/health")
    assert health.json() == {"status": "ready", "snapshot_id": "meralco-200kwh-2026-01-to-11"}
    rates = client.get("/api/v1/ds/rates").json()
    assert rates["snapshot_id"] == health.json()["snapshot_id"]
    assert rates["latest_billing_month"] == "2026-11"
    assert rates["latest_rate_php_per_kwh"] == "15.5510"
    assert len(rates["rates"]) == 11
    assert client.get("/docs").status_code == 200
    assert ANALYZE in client.get("/openapi.json").json()["paths"]


def test_documented_example_matches_exact_response_even_if_input_order_is_reversed(client, payload):
    payload["periods"].reverse()
    response = client.post(ANALYZE, json=payload)
    assert response.status_code == 200
    assert response.json() == json.loads((DATA / "two_periods_expected.json").read_text())


def test_one_period_without_rate_or_budget(client, payload):
    del payload["budget_30d_php"]
    payload["periods"] = [payload["periods"][1]]
    for field in ("rate_php_per_kwh", "rate_basis", "rate_reference"):
        del payload["periods"][0][field]
    result = client.post(ANALYZE, json=payload).json()
    assert result["comparison"] is None
    assert result["budget"] is None
    assert result["latest_period"]["estimated_30d_cost_php"] is None
    assert result["latest_period"]["kwh_per_day"] == "7.0000"


def test_zero_previous_consumption_has_absolute_change_and_null_percentages(client, payload):
    initial = payload["periods"][0]
    initial["start_reading_kwh"] = initial["end_reading_kwh"]
    comparison = client.post(ANALYZE, json=payload).json()["comparison"]
    assert comparison["raw_kwh_pct_change"] is None
    assert comparison["kwh_per_day_pct_change"] is None
    assert comparison["raw_kwh_change"] == "231.00"
    assert comparison["kwh_per_day_change"] == "7.0000"
    assert comparison["cost_comparison_status"] == "available"


def test_daily_usage_can_be_equal_despite_different_cycle_totals(client, payload):
    payload["periods"][1]["end_reading_kwh"] = "1819.50"
    comparison = client.post(ANALYZE, json=payload).json()["comparison"]
    assert comparison["raw_kwh_change"] == "19.50"
    assert comparison["kwh_per_day_pct_change"] == "0.00"
    assert comparison["cost_effects"]["usage_effect_30d_php"] == "0.00"


def test_gap_is_preserved_and_rate_basis_incompatibility_is_reported(client, payload):
    latest = payload["periods"][1]
    latest["start_date"] = "2026-09-30"
    latest["rate_reference"] = "different_benchmark"
    result = client.post(ANALYZE, json=payload).json()
    assert result["comparison"]["gap_days"] == 2
    assert result["comparison"]["cost_comparison_status"] == "incompatible_rate_basis"
    assert result["comparison"]["cost_effects"] is None
    assert result["latest_period"]["estimated_cycle_cost_php"] == "3479.21"


def test_two_periods_can_compare_usage_even_when_the_latest_rate_is_missing(client, payload):
    for field in ("rate_php_per_kwh", "rate_basis", "rate_reference"):
        del payload["periods"][1][field]
    result = client.post(ANALYZE, json=payload).json()
    assert result["comparison"]["cost_comparison_status"] == "missing_rate"
    assert result["comparison"]["cost_effects"] is None
    assert result["comparison"]["kwh_per_day_pct_change"] == "7.69"
    assert result["budget"] is None


@pytest.mark.parametrize("budget,over_budget,target", [
    ("3162.92", False, "0.000000"),
    ("3162.9150", False, "0.000000"),
    ("3162.914999", True, "0.000001"),
    ("0", True, "7.000000"),
])
def test_budget_uses_unrounded_cost_and_never_understates_target(client, payload, budget, over_budget, target):
    payload["budget_30d_php"] = budget
    result = client.post(ANALYZE, json=payload).json()["budget"]
    assert result["over_budget"] == over_budget
    assert result["target_kwh_reduction_per_day"] == target


@pytest.mark.parametrize("field,value,description", [
    ("start_date", "2026-09-27", "overlap"),
    ("start_date", "2026-10-31", "end_date must follow"),
    ("start_date", "2026-02-30", "day is out of range"),
    ("start_date", 1790553600, "YYYY-MM-DD"),
    ("end_reading_kwh", "1604", "continuous meter"),
    ("start_reading_kwh", "1606", "boundary meter reading"),
    ("rate_php_per_kwh", "0", "greater than 0"),
    ("rate_php_per_kwh", "-0.01", "unsigned decimal string"),
    ("rate_php_per_kwh", "NaN", "unsigned decimal string"),
    ("rate_php_per_kwh", 15.0615, "unsigned decimal string"),
    ("rate_basis", None, "requires both"),
    ("period_id", "period-1", "unique"),
    ("period_id", " ", "at least 1 character"),
])
def test_invalid_period_returns_actionable_422(client, payload, field, value, description):
    payload["periods"][1][field] = value
    response = client.post(ANALYZE, json=payload)
    assert response.status_code == 422
    assert any(description in issue["msg"] for issue in response.json()["detail"])


@pytest.mark.parametrize("problem", ["invalid_budget", "incomplete_reading", "duplicate_interval"])
def test_invalid_request_shape(client, payload, problem):
    if problem == "invalid_budget":
        payload["budget_30d_php"] = "-1"
    elif problem == "incomplete_reading":
        del payload["periods"][1]["end_reading_kwh"]
    else:
        payload["periods"][1] = {**payload["periods"][0], "period_id": "duplicate"}
    response = client.post(ANALYZE, json=payload)
    assert response.status_code == 422


def test_malformed_json_is_a_422(client):
    response = client.post(ANALYZE, content="{", headers={"Content-Type": "application/json"})
    assert response.status_code == 422
    assert response.json()["detail"][0]["type"] == "json_invalid"
