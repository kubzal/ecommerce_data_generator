import string
import random
import datetime as dt
import pandas as pd
from decimal import Decimal, ROUND_HALF_UP
from collections import defaultdict

import hashlib
import math

from constants import (
    CATEGORIES,
    FEMALE_NAMES,
    MALE_NAMES,
    LAST_NAMES,
    CITY_PROVINCE,
    PRICE_RANGES_TPL,
    PRICE_RANGES_CAT,
    BRANDS,
    TEMPLATES,
    SERIES_WORDS,
    BOOK_TITLES,
)


## USERS
def random_user_id(n=12):
    alphabet = string.ascii_letters + string.digits
    return "".join(random.choice(alphabet) for _ in range(n))


def normalize_email_part(s: str) -> str:
    diacritics_map = str.maketrans(
        {
            "ą": "a",
            "ć": "c",
            "ę": "e",
            "ł": "l",
            "ń": "n",
            "ó": "o",
            "ś": "s",
            "ź": "z",
            "ż": "z",
            "Ą": "a",
            "Ć": "c",
            "Ę": "e",
            "Ł": "l",
            "Ń": "n",
            "Ó": "o",
            "Ś": "s",
            "Ź": "z",
            "Ż": "z",
        }
    )
    return s.translate(diacritics_map).lower()


def random_phone_pl():
    first = random.choice("56789")
    rest = "".join(random.choice(string.digits) for _ in range(8))
    digits = first + rest
    return "+48 " + f"{digits[0:3]} {digits[3:6]} {digits[6:9]}"


def random_registration_date(start_year=2020, end_year=2025):
    start = dt.datetime(start_year, 1, 1)
    end = dt.datetime(end_year, 12, 31)
    delta_days = (end - start).days
    rand_days = random.randint(0, delta_days)
    return (start + dt.timedelta(days=rand_days)).date().isoformat()


def genderize_surname(last_name: str, is_female: bool) -> str:
    if not is_female:
        return last_name
    # Handle common Polish adjective-like endings
    replacements = [
        ("ński", "ńska"),
        ("dzki", "dzka"),
        ("cki", "cka"),
        ("ski", "ska"),
    ]
    for male, female in replacements:
        if last_name.endswith(male):
            return last_name[: -len(male)] + female
    # Surnames like Nowak, Mazur, Krawczyk, Wójcik stay the same
    return last_name


def generate_users(n: int = 50, premium_users_percentage: float = 0.2) -> pd.DataFrame:
    rows = []
    email_counter = defaultdict(int)

    premium_true_count = int(premium_users_percentage * n)  # exactly 20%
    premium_flags = [True] * premium_true_count + [False] * (n - premium_true_count)
    random.shuffle(premium_flags)

    # Create a pool of names with inferred gender
    name_pool = [(fn, "F") for fn in FEMALE_NAMES] + [(fn, "M") for fn in MALE_NAMES]

    for i in range(n):
        fn, gender = random.choice(name_pool)
        is_female = gender == "F"
        ln_masc = random.choice(LAST_NAMES)
        ln = genderize_surname(ln_masc, is_female)
        city, province = random.choice(CITY_PROVINCE)

        email_base = f"{normalize_email_part(fn)}.{normalize_email_part(ln)}"
        email_counter[email_base] += 1
        email = (
            f"{email_base}@example.com"
            if email_counter[email_base] == 1
            else f"{email_base}{email_counter[email_base]}@example.com"
        )

        row = {
            "id": random_user_id(12),
            "first_name": fn,
            "last_name": ln,
            "country": "Polska",
            "province": province,
            "city": city,
            "email": email,
            "phone": random_phone_pl(),
            "registration_date": random_registration_date(2020, 2025),
            "premium_subscrition_flag": premium_flags[i],
        }
        rows.append(row)

    df = pd.DataFrame(rows).sort_values("registration_date").reset_index(drop=True)

    return df


## PRODUCTS
def pick_tpl_prefix(name: str) -> str:
    # Return the leading noun phrase to map to price range (e.g., "Pasta do zębów")
    return (
        name.split("{brand}")[0]
        .strip()
        .replace("{series}", "")
        .replace(" {series}", "")
        .strip()
    )


def price_for_name(cat: str, name_fmt: str) -> float:
    prefix = pick_tpl_prefix(name_fmt)
    rng = PRICE_RANGES_TPL.get(prefix, PRICE_RANGES_CAT[cat])
    low, high = rng
    val = random.uniform(low, high)
    price = Decimal(val).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    # retail endings: .99 or .00
    price = Decimal(int(price)) + (
        Decimal("0.99") if random.random() < 0.7 else Decimal("0.00")
    )
    return float(price)


def random_product_id():
    return random.randint(10_000_000, 99_999_999)


def make_name(cat):
    b = random.choice(BRANDS[cat])
    t = random.choice(TEMPLATES[cat])
    return t.format(
        brand=b,
        series=random.choice(SERIES_WORDS),
        size=random.choice([20, 24, 26, 28, 30, 32]),
        storage=random.choice([64, 128, 256, 512]),
        screen=random.choice([13.3, 14, 15.6, 23.8, 24, 27, 31.5]),
        tech=random.choice(["QLED", "OLED", "MiniLED", "4K"]),
        hz=random.choice([60, 75, 120, 144, 165]),
        capacity=random.choice([10000, 20000, 30000]),
        weight=random.choice([2, 5, 7, 10, 12, 15, 20]),
        capacity_l=random.choice([15, 20, 25, 30, 40]),
        title=random.choice(BOOK_TITLES),
    ), t  # return both filled name and the template string


def generate_products(
    min_products_per_category: int = 10,
    max_products_per_category: int = 20,
    max_total: int = None,
    random_seed: int = 42,
) -> pd.DataFrame:
    rows = []
    used_names = set()
    used_ids = set()

    counts = {
        cat: random.randint(min_products_per_category, max_products_per_category)
        for cat in CATEGORIES
    }

    for cat in CATEGORIES:
        for _ in range(counts[cat]):
            pid = random_product_id()
            while pid in used_ids:
                pid = random_product_id()
            used_ids.add(pid)

            name, tmpl = make_name(cat)
            tries = 0
            while name in used_names and tries < 3:
                name, tmpl = make_name(cat)
                tries += 1
            if name in used_names:
                name = f"{name} {random.choice(['II', '2024', 'Limited', 'X'])}"
            used_names.add(name)

            price = price_for_name(cat, tmpl)

            rows.append(
                {
                    "id": pid,
                    "name": name,
                    "category": cat,
                    "price": price,
                }
            )

    df = pd.DataFrame(rows).reset_index(drop=True)

    if max_total is not None:
        df = df.sample(n=min(max_total, len(df)), random_state=random_seed).reset_index(
            drop=True
        )
    return df


## ORDERS
def random_order_id():
    # Use 10- or 11-digit ints to clearly differ from 8-digit product ids and string user ids
    return random.randint(1_000_000_000, 99_999_999_999)


def random_order_date(after_date: pd.Timestamp):
    start = after_date + pd.Timedelta(days=0)  # same day allowed
    end = pd.Timestamp(year=2025, month=12, day=31)
    if start > end:
        # If registration is after end, clamp to end (edge case; shouldn't happen with 2025 end)
        start = end
    delta_days = (end - start).days
    # If delta_days is 0, use the same day
    offset = 0 if delta_days == 0 else random.randint(0, delta_days)
    return (start + pd.Timedelta(days=offset)).date().isoformat()


def generate_orders(
    users_df: pd.DataFrame,
    products_df: pd.DataFrame,
    min_orders_per_user: int = 3,
    max_orders_per_user: int = 8,
) -> pd.DataFrame:
    # Prepare helper structures
    # user_ids = users_df["id"].tolist()
    product_ids = products_df["id"].tolist()

    # Convert user registration_date to datetime
    users_df["registration_date"] = pd.to_datetime(users_df["registration_date"])
    delivery_methods = ["courier", "parcel locker", "pickup"]

    # Decide number of orders (3–8 orders per user for diversity)
    orders_rows = []
    for uid, reg_date in zip(users_df["id"], users_df["registration_date"]):
        num_orders = random.randint(min_orders_per_user, max_orders_per_user)
        for _ in range(num_orders):
            pid = random.choice(product_ids)
            qty = random.randint(1, 4)
            orders_rows.append(
                {
                    "id": random_order_id(),
                    "status": random.choice(
                        ["CREATED", "PAID", "SHIPPED", "DELIVERED", "CANCELLED"]
                    ),
                    "order_date": random_order_date(reg_date),
                    "product_id": int(pid),
                    "user_id": uid,
                    "quantity": qty,
                    "delivery method": random.choice(delivery_methods),
                }
            )

    df = pd.DataFrame(orders_rows)

    # Ensure id uniqueness
    while df["id"].duplicated().any():
        dup_idx = df[df["id"].duplicated()].index
        df.loc[dup_idx, "id"] = [random_order_id() for _ in range(len(dup_idx))]

    # Save and display
    df = df.sort_values(["order_date"]).reset_index(drop=True)

    return df


## SUBSAMPLE
def deterministic_subsample(
    df: pd.DataFrame, student_id: int, n: int = None, frac: float = None
) -> pd.DataFrame:
    """
    Deterministically subsample rows from df based on integer student_id.
    Always returns the same subset for the same student_id.
    - n: fixed number of rows (optional)
    - frac: fraction of rows (optional, e.g. 0.1 for 10%)
    """
    if n is None and frac is None:
        frac = 0.10
    if n is not None and n < 0:
        raise ValueError("n must be non-negative")
    if frac is not None and not (0 < frac <= 1):
        raise ValueError("frac must be between 0 and 1")

    # Derive stable seed from integer student_id
    h = hashlib.sha256(str(student_id).encode("utf-8")).hexdigest()
    seed = int(h[:8], 16)  # 32-bit seed

    # Ensure stable base before sampling
    df = df.sort_values(["user_id", "order_date", "id"]).reset_index(drop=True)

    total = len(df)
    k = n if n is not None else math.ceil(frac * total)
    k = max(1, min(k, total))

    # Deterministic shuffle and subset
    shuffled = df.sample(frac=1.0, random_state=seed).reset_index(drop=True)
    return shuffled.iloc[:k].copy()

## SQL GENERATION
# df to SQL create table statements
def df_to_sql_create_table(df, table_name):
    dtype_mapping = {
        "int64": "INTEGER",
        "float64": "REAL",
        "object": "VARCHAR",
        "bool": "BOOLEAN",
        "datetime64[ns]": "TIMESTAMP",
    }

    columns = []
    for col, dtype in df.dtypes.items():
        sql_type = dtype_mapping.get(str(dtype), "TEXT")
        columns.append(f"{col} {sql_type}")

    columns_sql = ",\n  ".join(columns)
    create_table_sql = f"CREATE TABLE {table_name} (\n  {columns_sql}\n);"
    return create_table_sql

# df to SQL insert statements
def df_to_sql_insert_statements(df, table_name):
    statements = []
    for _, row in df.iterrows():
        columns = ", ".join(row.index)
        values = ", ".join(
            f"'{str(value).replace('\'', '\'\'')}'" if isinstance(value, str) else str(value)
            for value in row.values
        )
        statement = f"INSERT INTO {table_name} ({columns}) VALUES ({values});"
        statements.append(statement)
    return statements
