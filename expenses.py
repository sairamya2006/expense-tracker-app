import streamlit as st
import pandas as pd
from datetime import date
import matplotlib.pyplot as plt

st.set_page_config(page_title="Expense Tracker", layout="wide")

st.title("💰 Smart Expense Tracker & Analyzer")

# -------------------------------
# Session State
# -------------------------------
if "expenses" not in st.session_state:
    st.session_state.expenses = []

if "categories" not in st.session_state:
    st.session_state.categories = ["Food", "Travel", "Shopping", "Education", "Other"]

if "daily_notes" not in st.session_state:
    st.session_state.daily_notes = {}

# -------------------------------
# Sidebar Menu
# -------------------------------
menu = st.sidebar.radio(
    "📌 Menu",
    ["📊 Dashboard", "➕ Add Expense", "📋 View Expenses", "📊 Compare"]
)

# ===============================
# 📊 DASHBOARD
# ===============================
if menu == "📊 Dashboard":

    st.header("📊 Dashboard Overview")
    st.divider()

    if st.session_state.expenses:

        df = pd.DataFrame(st.session_state.expenses)
        df["Date"] = pd.to_datetime(df["Date"])

        today = pd.to_datetime(date.today())

        today_spending = df[df["Date"] == today]["Amount"].sum()
        month_spending = df[
            (df["Date"].dt.month == today.month) &
            (df["Date"].dt.year == today.year)
        ]["Amount"].sum()

        st.metric("💰 Today's Spending", f"₹{today_spending}")
        st.metric("📅 This Month", f"₹{month_spending}")

        st.divider()

        st.subheader("📊 Category-wise Spending")
        st.bar_chart(df.groupby("Category")["Amount"].sum())

    else:
        st.warning("No data available yet.")

# ===============================
# ➕ ADD + EDIT EXPENSE
# ===============================
elif menu == "➕ Add Expense":

    st.header("💸 Add / Edit Expense")
    st.divider()

    new_cat = st.text_input("➕ Add New Category")

    if st.button("Add Category"):
        if new_cat and new_cat not in st.session_state.categories:
            st.session_state.categories.append(new_cat)
            st.success(f"{new_cat} added!")

    # FORM (prevents button issues)
    with st.form("add_expense_form"):
        amount = st.number_input("💵 Amount", min_value=0)
        category = st.selectbox("📂 Category", st.session_state.categories)
        expense_date = st.date_input("📅 Date", date.today())

        submitted = st.form_submit_button("Add Expense")

        if submitted:
            st.session_state.expenses.append({
                "Amount": amount,
                "Category": category,
                "Date": expense_date
            })
            st.success("Expense Added!")

    st.divider()

    # -------------------------------
    # 📝 Daily Note
    # -------------------------------
    st.subheader("📝 Add Note for this Day")

    note = st.text_area("Write note (Birthday, event, etc.)", height=100)

    if st.button("Save Note"):
        if note.strip():
            st.session_state.daily_notes[str(expense_date)] = note
            st.success("Note saved!")
        else:
            st.warning("Note cannot be empty")

    # -------------------------------
    # Edit Section
    # -------------------------------
    if st.session_state.expenses:

        st.divider()
        st.subheader("✏️ Edit Existing Expense")

        df = pd.DataFrame(st.session_state.expenses)
        st.dataframe(df, use_container_width=True)

        selected_index = st.selectbox(
            "Select Expense to Edit",
            df.index
        )

        st.subheader("⚡ Quick Actions")

        if st.button("➕ Increase ₹100"):
            st.session_state.expenses[selected_index]["Amount"] += 100

        if st.button("➖ Decrease ₹100"):
            st.session_state.expenses[selected_index]["Amount"] = max(
                0, st.session_state.expenses[selected_index]["Amount"] - 100
            )

        if st.button("🗑️ Delete Expense"):
            st.session_state.expenses.pop(selected_index)
            st.warning("Deleted!")

        new_amount = st.number_input("Update Amount", min_value=0)

        if st.button("Update"):
            st.session_state.expenses[selected_index]["Amount"] = new_amount
            st.success("Updated!")

# ===============================
# 📋 VIEW EXPENSES
# ===============================
elif menu == "📋 View Expenses":

    st.header("📋 View Expenses")
    st.divider()

    if st.session_state.expenses:

        df = pd.DataFrame(st.session_state.expenses)
        df["Date"] = pd.to_datetime(df["Date"])

        option = st.selectbox(
            "🔍 Select View",
            ["All", "By Date", "This Week", "This Month"]
        )

        today = pd.to_datetime(date.today())

        if option == "By Date":
            selected_date = st.date_input("Select Date")
            filtered_df = df[df["Date"] == pd.to_datetime(selected_date)]

        elif option == "This Week":
            week_start = today - pd.Timedelta(days=today.weekday())
            filtered_df = df[df["Date"] >= week_start]

        elif option == "This Month":
            filtered_df = df[
                (df["Date"].dt.month == today.month) &
                (df["Date"].dt.year == today.year)
            ]
        else:
            filtered_df = df

        if not filtered_df.empty:

            st.dataframe(filtered_df, use_container_width=True)

            total = filtered_df["Amount"].sum()
            st.subheader(f"💵 Total: ₹{total}")

            if option == "By Date":
                st.subheader("📝 Note for this day")
                selected_date_str = str(selected_date)

                if selected_date_str in st.session_state.daily_notes:
                    st.info(st.session_state.daily_notes[selected_date_str])
                else:
                    st.warning("No note for this day")

            st.subheader("📊 Category-wise Spending")
            st.bar_chart(filtered_df.groupby("Category")["Amount"].sum())

        else:
            st.warning("No data for selected option")

    else:
        st.warning("No expenses added yet")

# ===============================
# 📊 COMPARE
# ===============================
elif menu == "📊 Compare":

    st.header("📊 Compare Expenses")
    st.divider()

    if st.session_state.expenses:

        df = pd.DataFrame(st.session_state.expenses)
        df["Date"] = pd.to_datetime(df["Date"])
        df["Date_str"] = df["Date"].astype(str)
        df["Month"] = df["Date"].dt.to_period("M").astype(str)

        chart_type = st.selectbox("📊 Chart Type", ["Bar", "Line", "Pie"])

        st.subheader("📅 Compare Dates")

        selected_dates = st.multiselect("Select Dates", df["Date_str"].unique())

        if selected_dates:
            grouped = df[df["Date_str"].isin(selected_dates)].groupby("Date_str")["Amount"].sum()

            st.dataframe(grouped, use_container_width=True)

            if chart_type == "Bar":
                st.bar_chart(grouped)
            elif chart_type == "Line":
                st.line_chart(grouped)
            else:
                fig, ax = plt.subplots()
                grouped.plot.pie(autopct='%1.1f%%', ax=ax)
                st.pyplot(fig)

        st.divider()

        st.subheader("📊 Compare Months")

        selected_months = st.multiselect("Select Months", df["Month"].unique())

        if selected_months:
            grouped_month = df[df["Month"].isin(selected_months)].groupby("Month")["Amount"].sum()

            st.dataframe(grouped_month, use_container_width=True)

            if chart_type == "Bar":
                st.bar_chart(grouped_month)
            elif chart_type == "Line":
                st.line_chart(grouped_month)
            else:
                fig, ax = plt.subplots()
                grouped_month.plot.pie(autopct='%1.1f%%', ax=ax)
                st.pyplot(fig)

    else:
        st.warning("No data to compare")
