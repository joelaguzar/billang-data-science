from dataclasses import dataclass
from decimal import Decimal, ROUND_CEILING, ROUND_HALF_UP

from .models import Period, PeriodResult

REFERENCE_DAYS = 30


@dataclass(frozen=True)
class Usage:
    days: int
    total_kwh: Decimal
    kwh_per_day: Decimal
    normalized_kwh: Decimal


def normalize(total_kwh: Decimal, days: int) -> Usage:
    daily = total_kwh / days
    return Usage(days, total_kwh, daily, total_kwh * REFERENCE_DAYS / days)


def percentage_change(previous: Decimal, current: Decimal) -> Decimal | None:
    return 100 * (current - previous) / previous if previous else None


def above_increase_threshold(previous: Decimal, current: Decimal, threshold: int) -> bool:
    return current * 100 > previous * (100 + threshold)


def format_decimal(value: Decimal, places: int, rounding=ROUND_HALF_UP) -> str:
    rounded = value.quantize(Decimal(1).scaleb(-places), rounding=rounding)
    return format(rounded if rounded else abs(rounded), "f")


def format_optional(value: Decimal | None, places: int) -> str | None:
    return None if value is None else format_decimal(value, places)


def measure(period: Period) -> Usage:
    return normalize(
        period.end_reading_kwh - period.start_reading_kwh, (period.end_date - period.start_date).days
    )


def describe_period(period: Period, usage: Usage) -> PeriodResult:
    rate = period.rate_php_per_kwh
    return PeriodResult(
        period_id=period.period_id,
        billing_days=usage.days,
        total_kwh=format_decimal(usage.total_kwh, 2),
        kwh_per_day=format_decimal(usage.kwh_per_day, 4),
        normalized_30d_kwh=format_decimal(usage.normalized_kwh, 2),
        estimated_cycle_cost_php=None if rate is None else format_decimal(usage.total_kwh * rate, 2),
        estimated_30d_cost_php=None if rate is None else format_decimal(usage.normalized_kwh * rate, 2),
        rate_php_per_kwh=None if rate is None else format(rate, "f"),
        rate_basis=period.rate_basis,
        rate_reference=period.rate_reference,
    )
