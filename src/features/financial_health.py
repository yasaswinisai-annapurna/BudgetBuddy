
def calculate_financial_health(income, total_spent, budget):
    income = float(income)
    total_spent = float(total_spent)
    budget = float(budget)

    if income <= 0:
        return {
            "score": 0,
            "status": "Insufficient Data",
            "suggestions": ["Enter a valid monthly income to calculate your score."]
        }

    score = 100
    suggestions = []

    spending_ratio = total_spent / income

    # Spending compared with income
    if spending_ratio > 1:
        score -= 40
        suggestions.append(
            "Your spending exceeds your income. Reduce non-essential expenses."
        )
    elif spending_ratio > 0.8:
        score -= 25
        suggestions.append(
            "Your spending is high compared with your income."
        )
    elif spending_ratio > 0.6:
        score -= 10
        suggestions.append(
            "Try reducing spending to improve your savings."
        )

    # Budget utilization
    if budget > 0:
        budget_ratio = total_spent / budget

        if budget_ratio > 1:
            score -= 25
            suggestions.append(
                "You exceeded your monthly budget."
            )
        elif budget_ratio >= 0.8:
            score -= 10
            suggestions.append(
                "You are approaching your budget limit."
            )
    else:
        suggestions.append(
            "Set a monthly budget to track spending more effectively."
        )

    score = max(0, min(score, 100))

    if score >= 80:
        status = "Excellent"
    elif score >= 60:
        status = "Good"
    elif score >= 40:
        status = "Needs Improvement"
    else:
        status = "Risky"

    if not suggestions:
        suggestions.append(
            "Great job! Continue monitoring your spending and saving consistently."
        )

    return {
        "score": score,
        "status": status,
        "suggestions": suggestions
    }
