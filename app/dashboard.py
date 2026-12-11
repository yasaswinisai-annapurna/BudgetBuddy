
import sys
import csv
from pathlib import Path
from datetime import date

import streamlit as st
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.features.budget_allocator import (
    CATEGORIES,
    PRESETS,
    load_plan,
    save_plan,
    category_balance,
    transfer_budget
)
from src.features.savings_goals import (
    load_goals,
    add_goal,
    add_savings,
    delete_goal
)
from src.features.spending_recommendations import generate_recommendations
from src.features.financial_health import calculate_financial_health
from src.features.monthly_reports import generate_monthly_report
from src.features.expense_categorizer import categorize_expense

EXPENSE_FILE = PROJECT_ROOT / "data" / "expenses.csv"
BUDGET_FILE = PROJECT_ROOT / "data" / "budget.csv"

EXPENSE_FILE.parent.mkdir(exist_ok=True)

if not EXPENSE_FILE.exists():
    with open(EXPENSE_FILE, "w", newline="") as file:
        csv.writer(file).writerow(
            ["date", "amount", "description", "category"]
        )


st.set_page_config(
    page_title="BudgetBuddy",
    page_icon="💰",
    layout="wide"
)


st.markdown("""
<style>
.stApp {
    background-color: #0B1120;
    color: #F8FAFC;
}
/* Remove excessive top spacing */
.block-container {
    padding-top: 1.5rem !important;
}
/* Make Streamlit top header match dark theme */
[data-testid="stHeader"] {
    background-color: #0B1120 !important;
}
[data-testid="stSidebar"] {
    background-color: #111827;
}

h1, h2, h3 {
    color: #38BDF8 !important;
}

p, label, .stMarkdown, .stCaption {
    color: #E2E8F0 !important;
}

[data-testid="stMetric"] {
    background-color: #1E293B;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #334155;
}

[data-testid="stMetricLabel"] {
    color: #CBD5E1 !important;
}

[data-testid="stMetricValue"] {
    color: #F8FAFC !important;
}

input, textarea {
    color: #F8FAFC !important;
    background-color: #1E293B !important;
}

[data-baseweb="select"] {
    color: #F8FAFC !important;
}

.stButton > button {
    background-color: #2563EB;
    color: white;
    border-radius: 8px;
    border: none;
}

.stButton > button:hover {
    background-color: #1D4ED8;
    color: white;
}


/* Force readable dark alert boxes */
[data-testid="stAlert"],
[data-testid="stAlert"] > div {
    background-color: #1E293B !important;
    color: #F8FAFC !important;
    border: 1px solid #475569 !important;
    opacity: 1 !important;
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] span,
[data-testid="stAlert"] [data-testid="stMarkdownContainer"],
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] p {
    color: #F8FAFC !important;
    opacity: 1 !important;
}

/* Sidebar text */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
    color: #E2E8F0 !important;
    opacity: 1 !important;
}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("💰 BudgetBuddy")
st.sidebar.caption("Personal Finance Intelligence")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Expenses",
        "Analytics",
        "AI Insights",
        "Budget Planner",
        "Savings Goals",
        "Smart Recommendations",
        "Financial Health",
        "Monthly Reports"
    ]
)

st.sidebar.divider()
st.sidebar.info("Track smarter. Save better.")

# Load expense records
df = pd.read_csv(EXPENSE_FILE)

if not df.empty:
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df = df.dropna(subset=["date", "amount"])

current_month = date.today().strftime("%Y-%m")

if not df.empty:
    monthly_df = df[
        df["date"].dt.strftime("%Y-%m") == current_month
    ].copy()
else:
    monthly_df = pd.DataFrame(
        columns=["date", "amount", "description", "category"]
    )

total_spent = monthly_df["amount"].sum()

# Read budget
budget = 0.0

if BUDGET_FILE.exists():
    budget_df = pd.read_csv(BUDGET_FILE)

    if not budget_df.empty:
        matching = budget_df[
            budget_df["month"] == current_month
        ]

        if not matching.empty:
            budget = float(matching.iloc[-1]["budget"])


# DASHBOARD
if page == "Dashboard":
    st.title("💰 BudgetBuddy")
    st.subheader("Your Personal Finance Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Monthly Spending", f"₹{total_spent:,.2f}")
    col2.metric("Monthly Budget", f"₹{budget:,.2f}")
    col3.metric("Remaining", f"₹{budget-total_spent:,.2f}")

    if budget > 0:
        st.progress(min(total_spent / budget, 1.0))

        if total_spent > budget:
            st.error("You exceeded your monthly budget!")
        elif total_spent >= budget * 0.8:
            st.warning("You have used 80% of your budget.")
        else:
            st.success("You're within your budget!")

    st.subheader("Recent Expenses")

    st.divider()

    st.subheader("🔮 Monthly Spending Forecast")

    from src.features.expense_forecast import forecast_monthly_spending

    forecast = forecast_monthly_spending(df)

    if forecast:
        f1, f2, f3 = st.columns(3)

        f1.metric(
            "Spent So Far",
            f"₹{forecast['spent']:,.2f}"
        )

        f2.metric(
            "Daily Average",
            f"₹{forecast['daily_average']:,.2f}"
        )

        f3.metric(
            "Projected Month-End Spending",
            f"₹{forecast['projected']:,.2f}"
        )

        st.caption(
            f"Days remaining in this month: "
            f"{forecast['days_remaining']}"
        )

        st.divider()
        st.subheader("📈 Historical Spending Comparison")

        previous_spending = forecast["previous_month_spending"]
        spending_change = forecast["spending_change_percent"]

        st.metric(
            "Previous Month Spending",
            f"₹{previous_spending:,.2f}"
        )

        if spending_change is not None:
            if spending_change > 0:
                st.warning(
                    f"Projected spending is {spending_change:.1f}% "
                    "higher than last month."
                )
            elif spending_change < 0:
                st.success(
                    f"Projected spending is {abs(spending_change):.1f}% "
                    "lower than last month."
                )
            else:
                st.info("Projected spending is equal to last month.")
        else:
            st.info(
                "Add expenses from the previous month "
                "to compare spending."
            )

        if budget > 0:
            if forecast["projected"] > budget:
                st.warning(
                    "At your current spending rate, "
                    "you may exceed your monthly budget."
                )
            else:
                st.success(
                    "Your current spending rate is "
                    "projected to stay within budget."
                )

        st.caption(
            "Projection uses your average spending per calendar day. "
            "It is a simple baseline, not a trained forecasting model."
        )
    else:
        st.info("Add expenses this month to generate a forecast.")


    if not monthly_df.empty:
        st.dataframe(
            monthly_df.sort_values("date", ascending=False).head(10),
            use_container_width=True
        )
    else:
        st.info("Add expenses to get started.")


# EXPENSE MANAGEMENT
elif page == "Expenses":
    st.title("💳 Expense Management")

    categories = [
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
        "Other"
    ]

    st.subheader("➕ Add New Expense")


    with st.form("expense_form"):
        amount = st.number_input(
            "Amount (₹)",
            min_value=1.0,
            step=10.0
        )

        description = st.text_input(
            "Description",
            placeholder="Example: Swiggy biryani"
        )

        # ML category prediction
        predicted_category = "Other"

        if description.strip():
            predicted_category = categorize_expense(description)

        st.caption(f"🤖 ML Suggested Category: {predicted_category}")

        categories = [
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
            "Other"
        ]

        # User can override ML prediction
        default_index = (
            categories.index(predicted_category)
            if predicted_category in categories
            else categories.index("Other")
        )

        category = st.selectbox(
            "Confirm or Change Category",
            categories,
            index=default_index
        )

        submitted = st.form_submit_button("Add Expense")

        if submitted:
            if description.strip():
                with open(EXPENSE_FILE, "a", newline="") as file:
                    writer = csv.writer(file)
                    writer.writerow([
                        date.today().isoformat(),
                        amount,
                        description.strip(),
                        category
                    ])

                st.success(f"Expense saved under {category}!")
                st.rerun()
            else:
                st.error("Please enter a description.")
            
    st.divider()
    st.subheader("🧾 Expense History")

    expense_history = pd.read_csv(EXPENSE_FILE)

    if expense_history.empty:
        st.info("No expenses available to delete.")
    else:
        expense_history.insert(
            0,
            "Expense ID",
            range(1, len(expense_history) + 1)
        )

        st.dataframe(
            expense_history,
            use_container_width=True,
            hide_index=True
        )

        selected_id = st.selectbox(
            "Select expense to delete",
            expense_history["Expense ID"],
            format_func=lambda idx: (
                f"ID {idx} | "
                f"{expense_history.iloc[idx - 1]['description']} | "
                f"₹{float(expense_history.iloc[idx - 1]['amount']):.2f}"
            )
        )

        confirm_delete = st.checkbox(
            "I confirm that I want to delete this expense."
        )

        if st.button("🗑️ Delete Selected Expense"):
            if confirm_delete:
                expenses_to_keep = pd.read_csv(EXPENSE_FILE)

                expenses_to_keep = expenses_to_keep.drop(
                    index=selected_id - 1
                )

                expenses_to_keep.to_csv(
                    EXPENSE_FILE,
                    index=False
                )

                st.success("Expense deleted successfully!")
                st.rerun()
            else:
                st.warning("Please confirm before deleting.")


# ANALYTICS
elif page == "Analytics":
    st.title("📊 Spending Analytics")

    if not monthly_df.empty:
        category_totals = monthly_df.groupby("category")["amount"].sum()

        left, right = st.columns(2)

        with left:
            st.subheader("Category Distribution")
            st.pyplot(category_totals.plot.pie(
                autopct="%1.1f%%",
                ylabel=""
            ).figure)

        with right:
            st.subheader("Category Spending")
            st.bar_chart(category_totals)

        st.subheader("Expense History")
        st.dataframe(monthly_df, use_container_width=True)

    else:
        st.info("Add expenses to view analytics.")


# AI INSIGHTS
elif page == "AI Insights":
    st.title("🧠 AI Spending Insights")

    st.write("Explore unusual transactions and spending patterns.")

    if not df.empty:
        largest = df.loc[df["amount"].idxmax()]

        st.metric(
            "Largest Recorded Expense",
            f"₹{largest['amount']:.2f}"
        )

        st.write("Description:", largest["description"])
        st.write("Category:", largest["category"])

        category_totals = df.groupby("category")["amount"].sum()

        if not category_totals.empty:
            highest_category = category_totals.idxmax()

            st.info(
                f"Your highest total spending category is "
                f"{highest_category} (₹{category_totals.max():.2f})."
            )

        st.divider()
        st.subheader("ML Anomaly Detection")

        if st.button("Run ML Anomaly Detection"):
            from src.models.anomaly_detector import detect_anomalies

            results = detect_anomalies()

            if not results:
                st.warning(
                    "Please add at least 5 transactions "
                    "before running anomaly detection."
                )
            else:
                results_df = pd.DataFrame(results)

                anomalies = results_df[
                    results_df["status"] == "Potential Anomaly"
                ]

                normal = results_df[
                    results_df["status"] == "Normal"
                ]

                st.subheader("ML Detection Results")

                col1, col2 = st.columns(2)

                col1.metric("Normal Transactions", len(normal))
                col2.metric("Potential Anomalies", len(anomalies))

                if not anomalies.empty:
                    st.error("Potentially unusual transactions detected!")
                    st.dataframe(anomalies, use_container_width=True)
                else:
                    st.success("No potential anomalies detected.")

                st.subheader("All Transactions")
                st.dataframe(results_df, use_container_width=True)

                st.caption(
                    "Anomaly detection flags unusual amounts, "
                    "not confirmed fraud or harmful spending."
                )

    else:
        st.info("Add transactions to generate insights.")


# BUDGET PLANNER
elif page == "Budget Planner":
    st.title("💰 Smart Budget Planner")
    st.write("Plan your salary or pocket money and track category-wise spending.")

    existing_plan = load_plan()

    profile_options = ["Student", "Salaried", "Custom"]

    default_profile = (
        existing_plan.get("profile", "Student")
        if existing_plan else "Student"
    )

    profile = st.selectbox(
        "Choose your profile",
        profile_options,
        index=profile_options.index(default_profile)
    )

    default_income = (
        float(existing_plan.get("income", 5000))
        if existing_plan else (5000.0 if profile == "Student" else 30000.0)
    )

    income = st.number_input(
        "Monthly Salary / Pocket Money (₹)",
        min_value=1.0,
        value=default_income,
        step=500.0
    )

    if existing_plan and existing_plan.get("profile") == profile:
        default_percentages = existing_plan.get("percentages", PRESETS.get(profile, {}))
    elif profile == "Custom":
        default_percentages = {category: 10 for category in CATEGORIES}
    else:
        default_percentages = PRESETS[profile]

    st.subheader("📊 Customize Category Allocation")
    st.caption("All category percentages must total 100%.")

    percentages = {}

    for category in CATEGORIES:
        percentages[category] = st.number_input(
            f"{category} (%)",
            min_value=0,
            max_value=100,
            value=int(default_percentages.get(category, 0)),
            step=1,
            key=f"allocation_{profile}_{category}"
        )

    percentage_total = sum(percentages.values())
    st.metric("Total Allocation", f"{percentage_total}%")

    if percentage_total != 100:
        st.warning("Your allocation must total exactly 100%.")

    if st.button("💾 Save Monthly Budget"):
        if percentage_total == 100:
            new_plan = {
                "profile": profile,
                "income": income,
                "percentages": percentages,
                "transfers": existing_plan.get("transfers", [])
                if existing_plan else []
            }

            save_plan(new_plan)
            st.success("Monthly budget saved!")
            st.rerun()
        else:
            st.error("Please make the allocation total exactly 100%.")

    saved_plan = load_plan()

    if saved_plan:
        plan_income = float(saved_plan["income"])
        plan_percentages = saved_plan["percentages"]

        spent_by_category = {
            category: float(
                monthly_df.loc[
                    monthly_df["category"] == category,
                    "amount"
                ].sum()
            )
            for category in CATEGORIES
        }

        st.divider()
        st.subheader("📈 Category Budget Status")

        budget_rows = []

        for category in CATEGORIES:
            allocated = (
                plan_income *
                float(plan_percentages.get(category, 0)) / 100
            )

            received = sum(
                float(t["amount"])
                for t in saved_plan.get("transfers", [])
                if t["to"] == category
            )

            sent = sum(
                float(t["amount"])
                for t in saved_plan.get("transfers", [])
                if t["from"] == category
            )

            adjusted_budget = allocated + received - sent
            spent = spent_by_category.get(category, 0)
            remaining = adjusted_budget - spent

            if remaining < 0:
                status = "Over Budget"
            elif adjusted_budget > 0 and spent >= adjusted_budget * 0.8:
                status = "Near Limit"
            else:
                status = "Within Budget"

            budget_rows.append({
                "Category": category,
                "Budget (₹)": round(adjusted_budget, 2),
                "Spent (₹)": round(spent, 2),
                "Remaining (₹)": round(remaining, 2),
                "Status": status
            })

        budget_status_df = pd.DataFrame(budget_rows)

        st.dataframe(
            budget_status_df,
            use_container_width=True,
            hide_index=True
        )

        over_budget = budget_status_df[
            budget_status_df["Status"] == "Over Budget"
        ]

        if not over_budget.empty:
            st.error("⚠️ Some categories are over budget.")
            st.dataframe(over_budget, use_container_width=True)

        st.divider()
        st.subheader("🔄 Smart Transfer Center")

        st.caption(
            "Transfer unused money between categories. "
            "Savings and Emergency cannot be used as transfer sources."
        )

        flexible_categories = [
            c for c in CATEGORIES
            if c not in {"Savings", "Emergency"}
        ]

        with st.form("transfer_preview_form"):
            source = st.selectbox(
                "Transfer FROM",
                flexible_categories
            )

            destination = st.selectbox(
                "Transfer TO",
                [c for c in CATEGORIES if c != source]
            )

            available = category_balance(
                saved_plan,
                source,
                spent_by_category.get(source, 0)
            )

            st.info(f"Available in {source}: ₹{available:.2f}")

            transfer_amount = st.number_input(
                "Transfer Amount (₹)",
                min_value=0.01,
                value=100.0,
                step=50.0
            )

            preview_clicked = st.form_submit_button("Preview Transfer")

        if preview_clicked:
            if available <= 0:
                st.error("No available money to transfer from this category.")
            elif transfer_amount > available:
                st.error(f"Maximum available transfer is ₹{available:.2f}.")
            else:
                st.session_state["pending_transfer"] = {
                    "from": source,
                    "to": destination,
                    "amount": float(transfer_amount)
                }

        pending = st.session_state.get("pending_transfer")

        if pending:
            st.divider()
            st.subheader("👀 Transfer Preview")

            st.write(
                f"Move ₹{pending['amount']:.2f} "
                f"from {pending['from']} to {pending['to']}?"
            )

            source_before = category_balance(
                saved_plan,
                pending["from"],
                spent_by_category.get(pending["from"], 0)
            )

            destination_before = category_balance(
                saved_plan,
                pending["to"],
                spent_by_category.get(pending["to"], 0)
            )

            st.write(
                f"{pending['from']}: ₹{source_before:.2f} "
                f"→ ₹{source_before - pending['amount']:.2f}"
            )

            st.write(
                f"{pending['to']}: ₹{destination_before:.2f} "
                f"→ ₹{destination_before + pending['amount']:.2f}"
            )

            col_confirm, col_cancel = st.columns(2)

            with col_confirm:
                confirm = st.button("✅ Confirm Transfer")

            with col_cancel:
                cancel = st.button("❌ Cancel Transfer")

            if confirm:
                success, message = transfer_budget(
                    saved_plan,
                    pending["from"],
                    pending["to"],
                    pending["amount"],
                    spent_by_category
                )

                if success:
                    st.session_state.pop("pending_transfer", None)
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

            if cancel:
                st.session_state.pop("pending_transfer", None)
                st.info("Transfer cancelled.")
                st.rerun()

        if saved_plan.get("transfers"):
            st.subheader("📜 Transfer History")
            st.dataframe(
                pd.DataFrame(saved_plan["transfers"]),
                use_container_width=True,
                hide_index=True
            )

    else:
        st.info("Save your monthly budget to view balances and transfers.")


# SAVINGS GOALS
elif page == "Savings Goals":
    st.title("🎯 Savings Goals")
    st.write("Create goals and track your savings progress.")

    # Create a new savings goal
    with st.form("create_goal_form"):
        goal_name = st.text_input("Goal Name")

        target_amount = st.number_input(
            "Target Amount (₹)",
            min_value=1.0,
            value=60000.0
        )

        initial_saved = st.number_input(
            "Already Saved (₹)",
            min_value=0.0,
            value=0.0
        )

        submitted = st.form_submit_button("Create Goal")

        if submitted:
            if not goal_name.strip():
                st.error("Enter a goal name.")

            elif initial_saved > target_amount:
                st.error("Saved amount cannot exceed target.")

            else:
                add_goal(
                    goal_name.strip(),
                    target_amount,
                    initial_saved
                )
                st.success("Goal created!")
                st.rerun()

    st.divider()

    # Display existing goals
    goals = load_goals()

    if not goals:
        st.info("No goals yet. Create your first goal!")

    for i, goal in enumerate(goals):

        target = float(goal["target"])
        saved = float(goal["saved"])

        progress = min(saved / target, 1.0) if target > 0 else 0

        st.subheader(f"🎯 {goal['name']}")

        col1, col2, col3 = st.columns(3)

        col1.metric("Target", f"₹{target:,.2f}")
        col2.metric("Saved", f"₹{saved:,.2f}")
        col3.metric(
            "Remaining",
            f"₹{max(target - saved, 0):,.2f}"
        )

        st.progress(progress)

        st.caption(f"Progress: {progress * 100:.1f}%")

        if progress >= 1:
            st.success("🎉 Goal completed!")

        # Add savings form
        with st.form(f"deposit_form_{i}"):

            amount = st.number_input(
                "Add Savings (₹)",
                min_value=1.0,
                value=500.0,
                key=f"saving_amount_{i}"
            )

            deposit = st.form_submit_button("💰 Add Savings")

        if deposit:
            if saved + amount > target:
                st.error(
                    "This deposit exceeds your savings goal target."
                )
            else:
                add_savings(i, amount)
                st.success("Savings added successfully!")
                st.rerun()

        # Delete button outside the form
        if st.button(
            "🗑️ Delete Goal",
            key=f"delete_savings_{i}"
        ):
            delete_goal(i)
            st.success("Goal deleted!")
            st.rerun()

        st.divider()


# SMART RECOMMENDATIONS
elif page == "Smart Recommendations":
    st.title("🤖 Smart Spending Recommendations")
    st.write("Suggestions based on your recorded spending patterns.")

    recommendations = generate_recommendations(df)

    for recommendation in recommendations:
        st.info(recommendation)

# FINANCIAL HEALTH
elif page == "Financial Health":
    st.title("💚 Financial Health Score")
    st.write("Understand your financial habits and spending health.")

    health = calculate_financial_health(
        income=load_plan().get("income", 0) if load_plan() else 0,
        total_spent=total_spent,
        budget=budget
    )

    st.metric(
        "Financial Health Score",
        f"{health['score']} / 100"
    )

    st.progress(health["score"] / 100)

    st.subheader(f"Status: {health['status']}")

    st.subheader("💡 Suggestions")

    for suggestion in health["suggestions"]:
        st.info(suggestion)

# MONTHLY REPORTS
elif page == "Monthly Reports":
    st.title("📊 Monthly Financial Reports")

    available_months = sorted(
        df["date"].dropna().dt.strftime("%Y-%m").unique(),
        reverse=True
    )

    if not available_months:
        st.info("Add expenses to generate monthly reports.")

    else:
        selected_month = st.selectbox(
            "Select Month",
            available_months
        )

        report = generate_monthly_report(df, selected_month)

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Spending",
            f"₹{report['total_spending']:,.2f}"
        )

        col2.metric(
            "Transactions",
            report["transaction_count"]
        )

        col3.metric(
            "Average Expense",
            f"₹{report['average_expense']:,.2f}"
        )

        st.subheader("Category-wise Spending")

        if not report["category_summary"].empty:
            st.bar_chart(report["category_summary"])

        st.subheader("Month Comparison")

        st.metric(
            "Previous Month Spending",
            f"₹{report['previous_month_spending']:,.2f}",
            delta=f"₹{report['spending_change']:,.2f}"
        )

        st.subheader("Download Report")

        report_df = df[
            df["date"].dt.strftime("%Y-%m") == selected_month
        ]

        csv_data = report_df.to_csv(index=False)

        st.download_button(
            "📥 Download Monthly CSV",
            data=csv_data,
            file_name=f"BudgetBuddy_Report_{selected_month}.csv",
            mime="text/csv"
        )