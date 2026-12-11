
import pandas as pd


def generate_recommendations(df):
    recommendations = []

    if df.empty:
        return ["Add expenses to receive personalized spending recommendations."]

    data = df.copy()

    data["date"] = pd.to_datetime(data["date"], errors="coerce")
    data["amount"] = pd.to_numeric(data["amount"], errors="coerce")

    data = data.dropna(subset=["date", "amount"])

    if data.empty:
        return ["Add valid expense records to generate insights."]

    current_month = pd.Timestamp.today().strftime("%Y-%m")

    current_data = data[
        data["date"].dt.strftime("%Y-%m") == current_month
    ]

    if current_data.empty:
        return ["No expenses recorded this month yet."]

    category_spending = current_data.groupby("category")["amount"].sum()

    highest_category = category_spending.idxmax()
    highest_amount = category_spending.max()

    recommendations.append(
        f"You spend the most on {highest_category} "
        f"this month: ₹{highest_amount:.2f}."
    )

    total_spending = current_data["amount"].sum()

    if total_spending > 0:
        category_share = highest_amount / total_spending * 100

        if category_share >= 40:
            recommendations.append(
                f"{highest_category} accounts for "
                f"{category_share:.1f}% of your monthly spending. "
                "Review this category for possible savings."
            )

    for category, amount in category_spending.items():
        if category != highest_category and amount > 0:
            recommendations.append(
                f"Review your spending in {category} "
                f"(₹{amount:.2f}) to identify possible reductions."
            )

    potential_saving = total_spending * 0.10

    recommendations.append(
        f"If you reduce your current monthly spending by 10%, "
        f"you could save approximately ₹{potential_saving:.2f}."
    )

    return recommendations
