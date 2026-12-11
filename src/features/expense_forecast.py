
import calendar
from datetime import date

import pandas as pd


def forecast_monthly_spending(expenses_df):
    today = date.today()

    if expenses_df.empty:
        return None

    df = expenses_df.copy()

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")

    df = df.dropna(subset=["date", "amount"])
    df = df[df["amount"] >= 0]

    current_month = df[
        (df["date"].dt.year == today.year)
        & (df["date"].dt.month == today.month)
    ]

    if current_month.empty:
        return None

    total_spent = float(current_month["amount"].sum())

    days_in_month = calendar.monthrange(
        today.year, today.month
    )[1]

    elapsed_days = today.day
    remaining_days = days_in_month - elapsed_days

    daily_average = total_spent / elapsed_days

    projected_spending = daily_average * days_in_month

    # Previous month comparison
    if today.month == 1:
        previous_year = today.year - 1
        previous_month = 12
    else:
        previous_year = today.year
        previous_month = today.month - 1

    previous_data = df[
        (df["date"].dt.year == previous_year)
        & (df["date"].dt.month == previous_month)
    ]

    previous_spending = float(previous_data["amount"].sum())

    if previous_spending > 0:
        spending_change_percent = (
            (projected_spending - previous_spending)
            / previous_spending
        ) * 100
    else:
        spending_change_percent = None

    return {
        "spent": round(total_spent, 2),
        "daily_average": round(daily_average, 2),
        "projected": round(projected_spending, 2),
        "days_remaining": remaining_days,
        "previous_month_spending": round(previous_spending, 2),
        "spending_change_percent": (
            round(spending_change_percent, 2)
            if spending_change_percent is not None
            else None
        )
    }
