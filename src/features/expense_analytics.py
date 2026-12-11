import csv
from collections import defaultdict
from pathlib import Path
import matplotlib.pyplot as plt

EXPENSE_FILE = Path("data/expenses.csv")


def analyze_expenses():
    if not EXPENSE_FILE.exists():
        print("No expense records found.")
        return

    category_totals = defaultdict(float)

    with open(EXPENSE_FILE, "r", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            category = row["category"]
            amount = float(row["amount"])
            category_totals[category] += amount

    if not category_totals:
        print("No expenses available.")
        return

    total = sum(category_totals.values())

    print("\n===== EXPENSE ANALYTICS =====")
    print(f"Total Spending: ₹{total:.2f}")

    print("\nCategory Breakdown:")

    for category, amount in sorted(
        category_totals.items(),
        key=lambda item: item[1],
        reverse=True
    ):
        percentage = (amount / total) * 100
        print(f"{category}: ₹{amount:.2f} ({percentage:.1f}%)")

    highest_category = max(
        category_totals,
        key=category_totals.get
    )

    print(
        f"\nHighest Spending Category: {highest_category}"
    )

    plt.figure(figsize=(8, 6))
    plt.pie(
        category_totals.values(),
        labels=category_totals.keys(),
        autopct="%1.1f%%"
    )

    plt.title("BudgetBuddy - Expense Distribution")
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    analyze_expenses()
