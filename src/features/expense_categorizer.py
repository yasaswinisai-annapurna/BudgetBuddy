import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
data = {
    "description": [
        "swiggy food order",
        "restaurant dinner",
        "pizza delivery",
        "bus ticket",
        "uber ride",
        "metro travel",
        "amazon shopping",
        "clothes purchase",
        "mobile recharge",
        "electricity bill",
        "college fees",
        "grocery shopping",
        "supermarket vegetables",
        "movie ticket",
        "netflix subscription"
    ],
    "category": [
        "Food", "Food", "Food",
        "Transport", "Transport", "Transport",
        "Shopping", "Shopping",
        "Bills", "Bills",
        "Education",
        "Groceries", "Groceries",
        "Entertainment", "Entertainment"
    ]
}
df = pd.DataFrame(data)
# Create ML pipeline
model = Pipeline([
    ("vectorizer", TfidfVectorizer()),
    ("classifier", MultinomialNB())
])

model.fit(df["description"], df["category"])

def categorize_expense(description):
    prediction = model.predict([description])
    return prediction[0]

if __name__ == "__main__":
    print("BudgetBuddy Expense Categorizer")

    while True:
        expense = input("\nEnter expense description (or 'exit'): ")

        if expense.lower() == "exit":
            break

        category = categorize_expense(expense)
        print("Predicted Category:", category)