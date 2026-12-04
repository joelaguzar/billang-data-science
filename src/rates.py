import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path
import re
from urllib.parse import urlsplit

from .models import RateRow, RateSnapshot

DATA = Path(__file__).resolve().parents[1] / "data"
RATE_CSV = DATA / "meralco_200kwh_2026.csv"
SNAPSHOT_ID = "meralco-200kwh-2026-01-to-11"
FIELDS = ("provider", "billing_month", "benchmark_kwh", "customer_class", "rate_php_per_kwh", "source_url")


def load_rates(path: Path = RATE_CSV) -> RateSnapshot:
    rows = []
    with path.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError("unexpected rate snapshot columns")
        for index, raw in enumerate(reader, start=2):
            if set(raw) != set(FIELDS) or any(not value for value in raw.values()):
                raise ValueError(f"missing or extra tariff data on line {index}")
            amount = raw["rate_php_per_kwh"]
            if not re.fullmatch(r"[0-9]+\.[0-9]{4}", amount):
                raise ValueError(f"invalid four-decimal rate on line {index}")
            try:
                numeric_rate = Decimal(amount)
            except InvalidOperation as error:
                raise ValueError(f"invalid rate on line {index}") from error
            if numeric_rate <= 0 or raw["benchmark_kwh"] != "200":
                raise ValueError(f"invalid rate or benchmark on line {index}")
            source = urlsplit(raw["source_url"])
            if source.scheme != "https" or source.netloc != "www.meralco.com.ph" or not source.path.endswith(".pdf"):
                raise ValueError(f"invalid Meralco source URL on line {index}")
            rows.append(RateRow.model_validate({**raw, "benchmark_kwh": 200}))
    rows.sort(key=lambda row: row.billing_month)
    if [row.billing_month for row in rows] != [f"2026-{month:02d}" for month in range(1, 12)]:
        raise ValueError("expected one unique row for every billing month from January to November 2026")
    latest = rows[-1]
    return RateSnapshot(
        snapshot_id=SNAPSHOT_ID,
        latest_billing_month=latest.billing_month,
        latest_rate_php_per_kwh=latest.rate_php_per_kwh,
        rates=rows,
    )
