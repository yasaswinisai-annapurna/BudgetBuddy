
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
PLAN_FILE = PROJECT_ROOT / "data" / "budget_plan.json"


CATEGORIES = [
    "Food",
    "Groceries",
    "Travel",
    "Shopping",
    "Education",
    "Health",
    "Bills",
    "Entertainment",
    "Personal Care",
    "Rent",
    "Savings",
    "Emergency",
    "Other"
]


PRESETS = {
    "Student": {
        "Food": 20,
        "Groceries": 10,
        "Travel": 12,
        "Shopping": 8,
        "Education": 8,
        "Health": 5,
        "Bills": 5,
        "Entertainment": 7,
        "Personal Care": 5,
        "Rent": 5,
        "Savings": 10,
        "Emergency": 3,
        "Other": 2
    },
    "Salaried": {
        "Food": 10,
        "Groceries": 8,
        "Travel": 8,
        "Shopping": 7,
        "Education": 5,
        "Health": 5,
        "Bills": 10,
        "Entertainment": 4,
        "Personal Care": 4,
        "Rent": 15,
        "Savings": 12,
        "Emergency": 7,
        "Other": 2
    }
}

def load_plan():
    if PLAN_FILE.exists():
        with open(PLAN_FILE, "r") as file:
            return json.load(file)
    return None


def save_plan(plan):
    PLAN_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(PLAN_FILE, "w") as file:
        json.dump(plan, file, indent=4)

def get_transfers(plan):
    return plan.setdefault("transfers", [])


def category_balance(plan, category, spent):
    income = float(plan["income"])
    base = income * float(plan["percentages"].get(category, 0)) / 100

    transfers = get_transfers(plan)

    received = sum(
        float(t["amount"])
        for t in transfers
        if t["to"] == category
    )

    sent = sum(
        float(t["amount"])
        for t in transfers
        if t["from"] == category
    )

    allocated = base + received - sent

    return allocated - float(spent)


def transfer_budget(plan, source, destination, amount, spent_by_category):
    protected = {"Savings", "Emergency"}

    if source == destination:
        return False, "Choose two different categories."

    if source in protected:
        return False, f"{source} is protected from transfers."

    if amount <= 0:
        return False, "Transfer amount must be greater than zero."

    available = category_balance(
        plan,
        source,
        spent_by_category.get(source, 0)
    )

    if amount > available:
        return False, (
            f"Only ₹{available:.2f} is available "
            f"in {source}."
        )

    plan.setdefault("transfers", []).append({
        "from": source,
        "to": destination,
        "amount": round(float(amount), 2)
    })

    save_plan(plan)

    return True, f"₹{amount:.2f} transferred from {source} to {destination}."
