import random
from datetime import date, datetime, timedelta
from urllib.parse import quote_plus

import numpy as np
import pandas as pd
from sqlalchemy import create_engine

# ---------------- CONFIG ----------------
MYSQL_USER = "root"
MYSQL_PASSWORD = "Dax@1109"  # <-- Replace with your MySQL root password
MYSQL_HOST = "localhost"
MYSQL_PORT = 3306
MYSQL_DB = "saas_analytics"

NUM_USERS = 3000
START_DATE = date(2025, 1, 1)
END_DATE = date(2026, 12, 15)
SEED = 42
# ----------------------------------------

random.seed(SEED)
np.random.seed(SEED)

CHANNELS = {
    "Organic Search": {"weight": 0.28, "base_churn": 0.045, "plan_probs": [0.45, 0.40, 0.15]},
    "Referral":       {"weight": 0.17, "base_churn": 0.035, "plan_probs": [0.35, 0.45, 0.20]},
    "Paid Search":    {"weight": 0.22, "base_churn": 0.065, "plan_probs": [0.55, 0.35, 0.10]},
    "Content / Blog": {"weight": 0.13, "base_churn": 0.055, "plan_probs": [0.55, 0.35, 0.10]},
    "Paid Social":    {"weight": 0.20, "base_churn": 0.115, "plan_probs": [0.75, 0.20, 0.05]},
}

PLANS = ["Starter", "Pro", "Enterprise"]
PLAN_PRICES = {"Starter": 29.00, "Pro": 79.00, "Enterprise": 199.00}
COUNTRIES = ["India", "United States", "United Kingdom", "Germany", "Canada", "Australia", "Singapore"]
COUNTRY_WEIGHTS = [0.22, 0.32, 0.14, 0.09, 0.09, 0.07, 0.07]
COMPANY_SIZES = ["1-10", "11-50", "51-200", "201-500", "500+"]


def add_months(d: date, months: int) -> date:
    month = d.month - 1 + months
    year = d.year + month // 12
    month = month % 12 + 1
    days_in_month = [
        31,
        29 if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0) else 28,
        31, 30, 31, 30, 31, 31, 30, 31, 30, 31,
    ]
    day = min(d.day, days_in_month[month - 1])
    return date(year, month, day)


def generate_dataset():
    channel_names = list(CHANNELS.keys())
    channel_weights = [CHANNELS[c]["weight"] for c in channel_names]
    total_days = (END_DATE - START_DATE).days

    users_rows = []
    subs_rows = []
    payments_rows = []
    events_rows = []

    sub_id = 1
    pay_id = 1
    event_id = 1

    for user_id in range(1, NUM_USERS + 1):
        # Slightly higher signup volume in later months to simulate SaaS growth
        day_offset = int(np.power(np.random.random(), 0.85) * total_days)
        signup_dt = START_DATE + timedelta(days=day_offset)

        channel = str(np.random.choice(channel_names, p=channel_weights))
        country = str(np.random.choice(COUNTRIES, p=COUNTRY_WEIGHTS))
        company_size = str(np.random.choice(COMPANY_SIZES, p=[0.35, 0.30, 0.20, 0.10, 0.05]))

        users_rows.append({
            "user_id": user_id,
            "signup_date": signup_dt,
            "acquisition_channel": channel,
            "country": country,
            "company_size": company_size,
        })

        # Initial onboarding engagement (first 14 days)
        high_engagement_prob = (
            0.72 if channel in ("Organic Search", "Referral")
            else 0.40 if channel == "Paid Social"
            else 0.58
        )
        is_engaged = random.random() < high_engagement_prob

        first_14_events = random.randint(4, 12) if is_engaged else random.randint(0, 2)
        for _ in range(first_14_events):
            ev_day = signup_dt + timedelta(days=random.randint(0, 13))
            if ev_day <= END_DATE:
                ev_time = datetime.combine(ev_day, datetime.min.time()) + timedelta(
                    seconds=random.randint(0, 86399)
                )
                ev_name = str(np.random.choice(
                    ["login", "feature_used", "export_report", "invite_teammate"],
                    p=[0.35, 0.40, 0.15, 0.10],
                ))
                events_rows.append({
                    "event_id": event_id,
                    "user_id": user_id,
                    "event_name": ev_name,
                    "event_timestamp": ev_time,
                })
                event_id += 1

        # Initial subscription
        plan = str(np.random.choice(PLANS, p=CHANNELS[channel]["plan_probs"]))
        current_sub_id = sub_id
        sub_id += 1
        sub_start = signup_dt

        base_churn = CHANNELS[channel]["base_churn"]
        monthly_churn = base_churn * (0.65 if is_engaged else 1.85)

        month_idx = 0
        while True:
            bill_date = add_months(signup_dt, month_idx)
            if bill_date > END_DATE:
                subs_rows.append({
                    "subscription_id": current_sub_id,
                    "user_id": user_id,
                    "plan_name": plan,
                    "monthly_price": PLAN_PRICES[plan],
                    "start_date": sub_start,
                    "end_date": None,
                    "status": "active",
                })
                break

            pay_status = str(np.random.choice(["paid", "failed", "refunded"], p=[0.965, 0.025, 0.010]))
            payments_rows.append({
                "payment_id": pay_id,
                "subscription_id": current_sub_id,
                "user_id": user_id,
                "payment_date": bill_date,
                "amount": PLAN_PRICES[plan],
                "payment_status": pay_status,
            })
            pay_id += 1

            # Ongoing monthly product events
            if month_idx > 0:
                monthly_ev_count = random.randint(2, 6) if is_engaged else random.randint(0, 2)
                for _ in range(monthly_ev_count):
                    ev_day = bill_date + timedelta(days=random.randint(0, 27))
                    if ev_day <= END_DATE:
                        ev_time = datetime.combine(ev_day, datetime.min.time()) + timedelta(
                            seconds=random.randint(0, 86399)
                        )
                        ev_name = str(np.random.choice(
                            ["login", "feature_used", "export_report", "invite_teammate"],
                            p=[0.40, 0.35, 0.15, 0.10],
                        ))
                        events_rows.append({
                            "event_id": event_id,
                            "user_id": user_id,
                            "event_name": ev_name,
                            "event_timestamp": ev_time,
                        })
                        event_id += 1

            # Churn check (higher early churn, stabilizes after month 2)
            early_multiplier = 1.45 if month_idx <= 2 else 0.85
            if random.random() < min(monthly_churn * early_multiplier, 0.45):
                cancel_date = min(bill_date + timedelta(days=random.randint(5, 27)), END_DATE)
                subs_rows.append({
                    "subscription_id": current_sub_id,
                    "user_id": user_id,
                    "plan_name": plan,
                    "monthly_price": PLAN_PRICES[plan],
                    "start_date": sub_start,
                    "end_date": cancel_date,
                    "status": "canceled",
                })
                break

            # Upgrade check (drives Expansion MRR and NRR)
            if month_idx >= 2 and plan != "Enterprise" and is_engaged and random.random() < 0.035:
                upgrade_date = min(bill_date + timedelta(days=15), END_DATE)
                subs_rows.append({
                    "subscription_id": current_sub_id,
                    "user_id": user_id,
                    "plan_name": plan,
                    "monthly_price": PLAN_PRICES[plan],
                    "start_date": sub_start,
                    "end_date": upgrade_date,
                    "status": "upgraded",
                })
                plan = "Pro" if plan == "Starter" else "Enterprise"
                current_sub_id = sub_id
                sub_id += 1
                sub_start = upgrade_date

            month_idx += 1

    return (
        pd.DataFrame(users_rows),
        pd.DataFrame(subs_rows),
        pd.DataFrame(payments_rows),
        pd.DataFrame(events_rows),
    )


def load_to_mysql(users_df, subs_df, payments_df, events_df):
    encoded_pw = quote_plus(MYSQL_PASSWORD)
    conn_str = f"mysql+mysqlconnector://{MYSQL_USER}:{encoded_pw}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"
    engine = create_engine(conn_str)

    print("Loading users...")
    users_df.to_sql("users", con=engine, if_exists="append", index=False, chunksize=1000, method="multi")
    print("Loading subscriptions...")
    subs_df.to_sql("subscriptions", con=engine, if_exists="append", index=False, chunksize=1000, method="multi")
    print("Loading payments...")
    payments_df.to_sql("payments", con=engine, if_exists="append", index=False, chunksize=1000, method="multi")
    print("Loading events...")
    events_df.to_sql("events", con=engine, if_exists="append", index=False, chunksize=1000, method="multi")

    print("\nAll tables loaded successfully!")
    print(f"Users:         {len(users_df):,}")
    print(f"Subscriptions: {len(subs_df):,}")
    print(f"Payments:      {len(payments_df):,}")
    print(f"Events:        {len(events_df):,}")


if __name__ == "__main__":
    u_df, s_df, p_df, e_df = generate_dataset()
    load_to_mysql(u_df, s_df, p_df, e_df)