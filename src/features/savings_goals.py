
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
GOALS_FILE = PROJECT_ROOT / "data" / "savings_goals.json"


def load_goals():
    if not GOALS_FILE.exists():
        return []

    try:
        with open(GOALS_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return []


def save_goals(goals):
    GOALS_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(GOALS_FILE, "w", encoding="utf-8") as file:
        json.dump(goals, file, indent=4)


def add_goal(name, target, saved):
    goals = load_goals()

    goals.append({
        "name": name,
        "target": float(target),
        "saved": float(saved)
    })

    save_goals(goals)


def add_savings(index, amount):
    goals = load_goals()

    if index < 0 or index >= len(goals):
        return False

    if amount <= 0:
        return False

    goals[index]["saved"] += float(amount)
    save_goals(goals)
    return True


def delete_goal(index):
    goals = load_goals()

    if index < 0 or index >= len(goals):
        return False

    goals.pop(index)
    save_goals(goals)
    return True
