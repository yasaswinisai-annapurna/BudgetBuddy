
import csv
from pathlib import Path

import numpy as np
from sklearn.ensemble import IsolationForest

EXPENSE_FILE = Path("data/expenses.csv")


def detect_anomalies():
    if not EXPENSE_FILE.exists():
        return []

    with open(EXPENSE_FILE, "r", newline="") as file:
        expenses = list(csv.DictReader(file))

    if len(expenses) < 5:
        return []

    amounts = np.array([
        [float(row["amount"])]
        for row in expenses
    ])

    model = IsolationForest(
        n_estimators=100,
        contamination="auto",
        random_state=42
    )

    model.fit(amounts)

    predictions = model.predict(amounts)
    scores = model.decision_function(amounts)

    results = []

    for i, row in enumerate(expenses):
        results.append({
            "date": row["date"],
            "description": row["description"],
            "category": row["category"],
            "amount": float(row["amount"]),
            "status": (
                "Potential Anomaly"
                if predictions[i] == -1
                else "Normal"
            ),
            "score": round(float(scores[i]), 4)
        })

    return results