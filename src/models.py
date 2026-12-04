from typing import Literal

from pydantic import BaseModel


class RateRow(BaseModel):
    provider: Literal["meralco"]
    billing_month: str
    benchmark_kwh: Literal[200]
    customer_class: Literal["non_lifeline"]
    rate_php_per_kwh: str
    source_url: str


class RateSnapshot(BaseModel):
    snapshot_id: str
    rate_basis: Literal["published_benchmark"] = "published_benchmark"
    rate_reference: Literal["meralco_200kwh_non_lifeline"] = "meralco_200kwh_non_lifeline"
    latest_billing_month: str
    latest_rate_php_per_kwh: str
    rates: list[RateRow]
