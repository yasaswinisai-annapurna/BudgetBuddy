import csv
from pathlib import Path
from datetime import date

from src.features.expense_categorizer import categorize_expense

DATA_FILE = Path("data/expenses.csv")


def initialize_file():
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

    if not DATA_FILE.exists():
        with open(DATA_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(
                ["date", "amount", "description", "category"]
            )


def add_expense():
    try:
        amount = float(input("Enter amount (₹): "))

        if amount <= 0:
            print("Amount must be greater than zero.")
            return

        description = input("Enter expense description: ").strip()

        if not description:
            print("Description cannot be empty.")
            return

        category = categorize_expense(description)

        with open(DATA_FILE, "a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(
                [date.today(), amount, description, category]
            )

        print("\nExpense added successfully!")
        print("ML Category:", category)

    except ValueError:
        print("Please enter a valid amount.")


def view_expenses():
    with open(DATA_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        expenses = list(reader)

    if not expenses:
        print("\nNo expenses recorded yet.")
        return

    print("\n--------- EXPENSE HISTORY ---------")

    total = 0

    for expense in expenses:
        amount = float(expense["amount"])
        total += amount

        print(
            f'{expense["date"]} | ₹{amount:.2f} | '
            f'{expense["description"]} | {expense["category"]}'
        )

    print("----------------------------------")
    print(f"Total spending: ₹{total:.2f}")


def main():
    initialize_file()

    while True:
        print("\n===== BUDGETBUDDY =====")
        print("1. Add Expense")
        print("2. View Expenses")
        print("3. Exit")

        choice = input("Choose an option: ")

        if choice == "1":
            add_expense()
        elif choice == "2":
            view_expenses()
        elif choice == "3":
            print("See you soon!")
            break
        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    main()