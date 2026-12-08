from datetime import date
from decimal import Decimal
import re
from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, StringConstraints, model_validator

Origin = Literal["synthetic", "app_input"]
RateBasis = Literal["landlord_flat_rate", "bill_stated_per_kwh_rate", "published_benchmark"]
CostStatus = Literal["available", "missing_rate", "incompatible_rate_basis"]
Label = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]


def parse_decimal(value: object) -> Decimal:
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", value):
        raise ValueError("use an unsigned decimal string, for example '14.7424'")
    return Decimal(value)


def parse_date(value: object) -> date:
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("use a date in YYYY-MM-DD format")
    return date.fromisoformat(value)


Nonnegative = Annotated[
    Decimal, Field(ge=0, max_digits=24), BeforeValidator(parse_decimal, json_schema_input_type=str)
]
Positive = Annotated[
    Decimal, Field(gt=0, max_digits=24), BeforeValidator(parse_decimal, json_schema_input_type=str)
]
IsoDate = Annotated[date, BeforeValidator(parse_date, json_schema_input_type=str)]


class Period(BaseModel):
    model_config = ConfigDict(extra="forbid")

    period_id: Label
    start_date: IsoDate
    end_date: IsoDate
    start_reading_kwh: Nonnegative
    end_reading_kwh: Nonnegative
    rate_php_per_kwh: Positive | None = None
    rate_basis: RateBasis | None = None
    rate_reference: Label | None = None

    @model_validator(mode="after")
    def validate_period(self):
        if self.end_date <= self.start_date:
            raise ValueError("end_date must follow start_date")
        if self.end_reading_kwh < self.start_reading_kwh:
            raise ValueError("end_reading_kwh must be at least start_reading_kwh on a continuous meter")
        provenance = (self.rate_basis, self.rate_reference)
        if self.rate_php_per_kwh is None and any(item is not None for item in provenance):
            raise ValueError("omit rate_basis and rate_reference when the rate is unavailable")
        if self.rate_php_per_kwh is not None and any(item is None for item in provenance):
            raise ValueError("a rate requires both rate_basis and rate_reference")
        return self


class ConsumptionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    data_origin: Origin
    periods: Annotated[list[Period], Field(min_length=1, max_length=2)]
    budget_30d_php: Nonnegative | None = None

    @model_validator(mode="after")
    def validate_period_pair(self):
        self.periods.sort(key=lambda period: period.start_date)
        if len(self.periods) == 2:
            previous, latest = self.periods
            if previous.period_id == latest.period_id:
                raise ValueError("period IDs must be unique")
            if latest.start_date < previous.end_date:
                raise ValueError("periods cannot overlap or duplicate an interval")
            if latest.start_date == previous.end_date and latest.start_reading_kwh != previous.end_reading_kwh:
                raise ValueError("periods sharing a boundary date must share the boundary meter reading")
        return self


class PeriodResult(BaseModel):
    period_id: str
    billing_days: int
    total_kwh: str
    kwh_per_day: str
    normalized_30d_kwh: str
    estimated_cycle_cost_php: str | None
    estimated_30d_cost_php: str | None
    rate_php_per_kwh: str | None
    rate_basis: RateBasis | None
    rate_reference: str | None


class CostEffects(BaseModel):
    usage_effect_30d_php: str
    rate_effect_30d_php: str
    total_30d_change_php: str
    cycle_length_adjustment_php: str
    total_cycle_cost_change_php: str


class Comparison(BaseModel):
    previous_period_id: str
    previous_billing_days: int
    gap_days: int
    raw_kwh_change: str
    raw_kwh_pct_change: str | None
    kwh_per_day_change: str
    kwh_per_day_pct_change: str | None
    cost_comparison_status: CostStatus
    cost_effects: CostEffects | None


class BudgetResult(BaseModel):
    budget_30d_php: str
    over_budget: bool
    target_kwh_reduction_per_day: str


class ConsumptionResult(BaseModel):
    data_origin: Origin
    latest_period: PeriodResult
    comparison: Comparison | None
    budget: BudgetResult | None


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


class HealthResult(BaseModel):
    status: Literal["ready"] = "ready"
    snapshot_id: str
