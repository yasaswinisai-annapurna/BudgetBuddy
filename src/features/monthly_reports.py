
import pandas as pd


def generate_monthly_report(df, selected_month):
    if df.empty:
        return {
            "total_spending": 0,
            "transaction_count": 0,
            "average_expense": 0,
            "category_summary": pd.DataFrame(),
            "previous_month_spending": 0,
            "spending_change": 0
        }

    data = df.copy()

    data["date"] = pd.to_datetime(data["date"], errors="coerce")
    data["amount"] = pd.to_numeric(data["amount"], errors="coerce")

    data = data.dropna(subset=["date", "amount"])

    selected = data[
        data["date"].dt.strftime("%Y-%m") == selected_month
    ]

    selected_total = selected["amount"].sum()

    category_summary = (
        selected.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    transaction_count = len(selected)

    average_expense = (
        selected_total / transaction_count
        if transaction_count > 0 else 0
    )

    selected_period = pd.Period(selected_month, freq="M")
    previous_month = str(selected_period - 1)

    previous_data = data[
        data["date"].dt.strftime("%Y-%m") == previous_month
    ]

    previous_total = previous_data["amount"].sum()

    spending_change = selected_total - previous_total

    return {
        "total_spending": float(selected_total),
        "transaction_count": transaction_count,
        "average_expense": float(average_expense),
        "category_summary": category_summary,
        "previous_month_spending": float(previous_total),
        "spending_change": float(spending_change)
    }
