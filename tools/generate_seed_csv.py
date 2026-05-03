from __future__ import annotations

import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

from faker import Faker

OUT_DIR = Path(__file__).resolve().parent.parent / "data" / "seed_csv"
OUT_DIR.mkdir(parents=True, exist_ok=True)

fake = Faker()
Faker.seed(42)
random.seed(42)


def write_csv(path: Path, header: list[str], rows: list[tuple]) -> int:
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    return len(rows)


def gen_customers(n: int) -> list[tuple]:
    now = datetime.now(timezone.utc)
    return [
        (
            i,
            fake.first_name(),
            fake.last_name(),
            f"cust{i}@example.com",
            fake.phone_number()[:20],
            f"{random.randint(0, 9999):04d}",
            fake.country_code(),
            (now - timedelta(days=random.randint(30, 365))).isoformat(),
            (now - timedelta(days=random.randint(0, 30))).isoformat(),
        )
        for i in range(1, n + 1)
    ]


def gen_products(n: int) -> list[tuple]:
    now = datetime.now(timezone.utc)
    categories = ["electronics", "apparel", "grocery", "home", "books"]
    return [
        (
            i,
            f"SKU-{i:05d}",
            fake.catch_phrase(),
            random.choice(categories),
            random.randint(500, 50000),
            (now - timedelta(days=random.randint(60, 730))).isoformat(),
        )
        for i in range(1, n + 1)
    ]


def gen_orders(n: int, n_customers: int, n_products: int) -> list[tuple]:
    now = datetime.now(timezone.utc)
    statuses = ["pending", "shipped", "delivered", "returned"]
    rows: list[tuple] = []
    for i in range(1, n + 1):
        cid = random.randint(1, n_customers)
        pid = random.randint(1, n_products)
        qty = random.randint(1, 5)
        created = now - timedelta(hours=random.randint(24, 24 * 30))
        updated = created + timedelta(minutes=random.randint(0, 48))
        rows.append((
            i,
            cid,
            pid,
            qty,
            qty * random.randint(500, 10000),
            random.choice(statuses),
            created.isoformat(),
            updated.isoformat(),
        ))
    return rows


def main() -> None:
    c = write_csv(
        OUT_DIR / "customers.csv",
        ["customer_id", "first_name", "last_name", "email", "phone",
         "ssn_last4", "country", "created_at", "updated_at"],
        gen_customers(200),
    )
    p = write_csv(
        OUT_DIR / "products.csv",
        ["product_id", "sku", "name", "category", "unit_price_cents", "created_at"],
        gen_products(50),
    )
    o = write_csv(
        OUT_DIR / "orders.csv",
        ["order_id", "customer_id", "product_id", "quantity", "total_cents",
         "status", "created_at", "updated_at"],
        gen_orders(500, 200, 50),
    )
    print(f"wrote: customers={c} products={p} orders={o}")


if __name__ == "__main__":
    main()