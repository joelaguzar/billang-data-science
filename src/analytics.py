from dataclasses import dataclass
from decimal import Decimal, ROUND_CEILING, ROUND_HALF_UP, localcontext
from fractions import Fraction

from .models import (
    BudgetResult,
    Comparison,
    ConsumptionRequest,
    ConsumptionResult,
    CostEffects,
    CostStatus,
    Period,
    PeriodResult,
)

REFERENCE_DAYS = 30


@dataclass(frozen=True)
class Usage:
    days: int
    total_kwh: Decimal
    kwh_per_day: Decimal
    normalized_kwh: Decimal


@dataclass(frozen=True)
class Change:
    usage: Decimal
    rate: Decimal
    normalized_total: Decimal
    cycle_length: Decimal
    cycle_total: Decimal


def normalize(total_kwh: Decimal, days: int) -> Usage:
    daily = total_kwh / days
    return Usage(days, total_kwh, daily, total_kwh * REFERENCE_DAYS / days)


def percentage_change(previous: Decimal, current: Decimal) -> Decimal | None:
    return 100 * (current - previous) / previous if previous else None


def above_increase_threshold(previous: Decimal, current: Decimal, threshold: int) -> bool:
    return current * 100 > previous * (100 + threshold)


def cost_change(previous: Usage, latest: Usage, previous_rate: Decimal, latest_rate: Decimal) -> Change:
    old_energy, new_energy = previous.normalized_kwh, latest.normalized_kwh
    usage = (new_energy - old_energy) * (previous_rate + latest_rate) / 2
    rate = (latest_rate - previous_rate) * (old_energy + new_energy) / 2
    normalized = new_energy * latest_rate - old_energy * previous_rate
    cycle_total = latest.total_kwh * latest_rate - previous.total_kwh * previous_rate
    cycle_length = (latest.total_kwh - new_energy) * latest_rate - (
        previous.total_kwh - old_energy
    ) * previous_rate
    return Change(usage, rate, normalized, cycle_length, cycle_total)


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


def compare_periods(previous: Period, latest: Period, latest_usage: Usage) -> Comparison:
    previous_usage = measure(previous)
    previous_rate, latest_rate = previous.rate_php_per_kwh, latest.rate_php_per_kwh
    effects = None
    status: CostStatus
    if previous_rate is None or latest_rate is None:
        status = "missing_rate"
    elif (previous.rate_basis, previous.rate_reference) != (latest.rate_basis, latest.rate_reference):
        status = "incompatible_rate_basis"
    else:
        status = "available"
        change = cost_change(previous_usage, latest_usage, previous_rate, latest_rate)
        effects = CostEffects(
            usage_effect_30d_php=format_decimal(change.usage, 2),
            rate_effect_30d_php=format_decimal(change.rate, 2),
            total_30d_change_php=format_decimal(change.normalized_total, 2),
            cycle_length_adjustment_php=format_decimal(change.cycle_length, 2),
            total_cycle_cost_change_php=format_decimal(change.cycle_total, 2),
        )
    return Comparison(
        previous_period_id=previous.period_id,
        previous_billing_days=previous_usage.days,
        gap_days=(latest.start_date - previous.end_date).days,
        raw_kwh_change=format_decimal(latest_usage.total_kwh - previous_usage.total_kwh, 2),
        raw_kwh_pct_change=format_optional(percentage_change(previous_usage.total_kwh, latest_usage.total_kwh), 2),
        kwh_per_day_change=format_decimal(latest_usage.kwh_per_day - previous_usage.kwh_per_day, 4),
        kwh_per_day_pct_change=format_optional(
            percentage_change(previous_usage.kwh_per_day, latest_usage.kwh_per_day), 2
        ),
        cost_comparison_status=status,
        cost_effects=effects,
    )


def calculate_budget(budget: Decimal, rate: Decimal, usage: Usage) -> BudgetResult:
    cost = Fraction(usage.total_kwh) * REFERENCE_DAYS * Fraction(rate)
    scaled_budget = Fraction(budget) * usage.days
    reduction = max(Fraction(0), (cost - scaled_budget) / (REFERENCE_DAYS * Fraction(rate) * usage.days))
    # Integer ceiling preserves the target even at a six-decimal boundary.
    target = -(-reduction.numerator * 1_000_000 // reduction.denominator)
    return BudgetResult(
        budget_30d_php=format_decimal(budget, 2),
        over_budget=cost > scaled_budget,
        target_kwh_reduction_per_day=format_decimal(Decimal(target).scaleb(-6), 6, ROUND_CEILING),
    )


def analyze_consumption(request: ConsumptionRequest) -> ConsumptionResult:
    with localcontext() as context:
        context.prec = 80
        latest = request.periods[-1]
        usage = measure(latest)
        comparison = compare_periods(request.periods[0], latest, usage) if len(request.periods) == 2 else None
        budget = None
        if request.budget_30d_php is not None and latest.rate_php_per_kwh is not None:
            budget = calculate_budget(request.budget_30d_php, latest.rate_php_per_kwh, usage)
        return ConsumptionResult(
            data_origin=request.data_origin,
            latest_period=describe_period(latest, usage),
            comparison=comparison,
            budget=budget,
        )
