import csv
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Optional


REQUIRED_COLUMNS = {
    "product_id",
    "category",
    "stock_level",
    "reorder_threshold",
    "unit_price",
}


def parse_quantity(value: Optional[str]) -> Optional[Decimal]:
    if value is None or not value.strip():
        return None

    try:
        quantity = Decimal(value.strip())
    except InvalidOperation:
        return None

    return quantity if quantity.is_finite() else None


def review_reason(value: Optional[str], field: str) -> str:
    if value is None or not value.strip():
        return f"{field} is blank"
    return f"{field} is not numeric"


def check_inventory(csv_path: Path) -> int:
    try:
        inventory_file = csv_path.open(newline="", encoding="utf-8")
    except FileNotFoundError:
        print(f"Error: inventory file not found: {csv_path}", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"Error: could not read {csv_path}: {error}", file=sys.stderr)
        return 1

    with inventory_file:
        reader = csv.DictReader(inventory_file)
        missing_columns = REQUIRED_COLUMNS - set(reader.fieldnames or [])
        if missing_columns:
            columns = ", ".join(sorted(missing_columns))
            print(f"Error: CSV is missing required columns: {columns}", file=sys.stderr)
            return 1

        low_stock = []
        manual_review = []

        for row in reader:
            stock_value = row.get("stock_level")
            threshold_value = row.get("reorder_threshold")
            stock_level = parse_quantity(stock_value)
            reorder_threshold = parse_quantity(threshold_value)
            product_id = row.get("product_id") or ""
            category = row.get("category") or ""

            if stock_level is None or reorder_threshold is None:
                reasons = []
                if stock_level is None:
                    reasons.append(review_reason(stock_value, "stock_level"))
                if reorder_threshold is None:
                    reasons.append(review_reason(threshold_value, "reorder_threshold"))
                manual_review.append((product_id, ", ".join(reasons)))
            elif stock_level < reorder_threshold:
                low_stock.append((product_id, category))

    print("Items below reorder threshold:")
    if low_stock:
        for product_id, category in low_stock:
            print(f"{product_id} | {category}")
    else:
        print("None")

    print("\nItems needing manual review:")
    if manual_review:
        for product_id, reason in manual_review:
            print(f"{product_id} | {reason}")
    else:
        print("None")

    return 0


def main() -> int:
    return check_inventory(Path("inventory_data.csv"))


if __name__ == "__main__":
    raise SystemExit(main())