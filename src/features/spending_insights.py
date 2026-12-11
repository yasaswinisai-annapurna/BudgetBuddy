import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean

EXPENSE_FILE = Path("data/expenses.csv")


def generate_insights():
    if not EXPENSE_FILE.exists():
        print("No expense data found.")
        return

    expenses = []

    with open(EXPENSE_FILE, "r", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            expenses.append({
                "amount": float(row["amount"]),
                "category": row["category"],
                "description": row["description"]
            })

    if not expenses:
        print("Add expenses to generate insights.")
        return

    category_totals = defaultdict(float)

    for expense in expenses:
        category_totals[expense["category"]] += expense["amount"]

    amounts = [expense["amount"] for expense in expenses]
    average_expense = mean(amounts)

    print("\n===== BUDGETBUDDY SMART INSIGHTS =====")

    print(f"Average expense: ₹{average_expense:.2f}")

    largest = max(expenses, key=lambda x: x["amount"])

    print(
        f"\nLargest expense: ₹{largest['amount']:.2f}"
        f" ({largest['description']})"
    )

    highest_category = max(
        category_totals,
        key=category_totals.get
    )

    print(
        f"\nHighest spending category: {highest_category}"
        f" (₹{category_totals[highest_category]:.2f})"
    )

    print("\nSuggestions:")

    if largest["amount"] > 2 * average_expense:
        print(
            "- Review your largest expense. "
            "It is more than twice your average transaction."
        )

    if category_totals[highest_category] > sum(amounts) * 0.5:
        print(
            f"- More than half your spending is in "
            f"{highest_category}. Review whether you can reduce it."
        )

    if all(
        largest["amount"] <= 2 * average_expense
        and category_totals[highest_category] <= sum(amounts) * 0.5
        for _ in [1]
    ):
        print("- Your recorded spending has no obvious concentration warning.")

    print("\nKeep tracking expenses to discover more patterns!")


if __name__ == "__main__":
    generate_insights()
