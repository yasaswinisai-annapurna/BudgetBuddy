import csv
from pathlib import Path
from datetime import date

EXPENSE_FILE = Path("data/expenses.csv")
BUDGET_FILE = Path("data/budget.csv")


def set_budget():
    amount = float(input("Enter your monthly budget: ₹"))

    if amount <= 0:
        print("Budget must be greater than zero.")
        return

    with open(BUDGET_FILE, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["month", "budget"])
        writer.writerow([date.today().strftime("%Y-%m"), amount])

    print(f"Monthly budget set to ₹{amount:.2f}")


def get_budget():
    if not BUDGET_FILE.exists():
        return None

    with open(BUDGET_FILE, "r") as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row["month"] == date.today().strftime("%Y-%m"):
                return float(row["budget"])

    return None


def get_monthly_spending():
    if not EXPENSE_FILE.exists():
        return 0

    total = 0
    current_month = date.today().strftime("%Y-%m")

    with open(EXPENSE_FILE, "r") as file:
        reader = csv.DictReader(file)

        for row in reader:
            if row["date"].startswith(current_month):
                total += float(row["amount"])

    return total


def check_budget():
    budget = get_budget()

    if budget is None:
        print("No budget set for this month. Please set one first.")
        return

    spent = get_monthly_spending()
    remaining = budget - spent

    print("\n------ MONTHLY BUDGET ------")
    print(f"Budget:    ₹{budget:.2f}")
    print(f"Spent:     ₹{spent:.2f}")
    print(f"Remaining: ₹{remaining:.2f}")

    percentage = (spent / budget) * 100
    print(f"Used: {percentage:.1f}%")

    if spent > budget:
        print("⚠️ ALERT: You exceeded your monthly budget!")
    elif percentage >= 80:
        print("⚠️ Warning: You have used 80% of your budget.")
    else:
        print("✅ You are within your budget!")


if __name__ == "__main__":
    while True:
        print("\n1. Set Monthly Budget")
        print("2. Check Monthly Budget")
        print("3. Exit")

        choice = input("Choose an option: ")

        if choice == "1":
            set_budget()
        elif choice == "2":
            check_budget()
        elif choice == "3":
            break
        else:
            print("Invalid choice.")