import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from charts.chart_generator import ChartGenerator
from controllers.auth_controller import AuthController
from controllers.finance_controller import CATEGORIES, FinanceController
from database.db_manager import DatabaseManager
from reports.exporter import ReportExporter


class SmartExpenseApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SmartExpense AI")
        self.geometry("1120x720")
        self.minsize(980, 640)
        self.configure(bg="#f6f7fb")

        self.db = DatabaseManager()
        self.auth = AuthController(self.db)
        self.finance = FinanceController(self.db)
        self.charts = ChartGenerator()
        self.exporter = ReportExporter()
        self.current_user = None
        self.dark_mode = False

        self._configure_styles()
        self.show_login()

    def _configure_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TButton", padding=8, font=("Segoe UI", 10))
        style.configure("TLabel", background="#f6f7fb", font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 18, "bold"))
        style.configure("Metric.TLabel", font=("Segoe UI", 14, "bold"))
        style.configure("Treeview", rowheight=26)

    def clear(self):
        for widget in self.winfo_children():
            widget.destroy()

    def show_login(self):
        self.clear()
        frame = ttk.Frame(self, padding=32)
        frame.place(relx=0.5, rely=0.5, anchor="center")

        ttk.Label(frame, text="SmartExpense AI", style="Header.TLabel").grid(row=0, column=0, columnspan=2, pady=12)
        ttk.Label(frame, text="Username").grid(row=1, column=0, sticky="w")
        username = ttk.Entry(frame, width=34)
        username.grid(row=1, column=1, pady=6)
        ttk.Label(frame, text="Password").grid(row=2, column=0, sticky="w")
        password = ttk.Entry(frame, width=34, show="*")
        password.grid(row=2, column=1, pady=6)

        def do_login():
            try:
                self.current_user = self.auth.login(username.get(), password.get())
                self.show_dashboard()
            except Exception as exc:
                messagebox.showerror("Login failed", str(exc))

        ttk.Button(frame, text="Login", command=do_login).grid(row=3, column=0, columnspan=2, sticky="ew", pady=8)
        ttk.Button(frame, text="Create Account", command=self.show_register).grid(row=4, column=0, columnspan=2, sticky="ew")

    def show_register(self):
        self.clear()
        frame = ttk.Frame(self, padding=32)
        frame.place(relx=0.5, rely=0.5, anchor="center")

        ttk.Label(frame, text="Create SmartExpense Account", style="Header.TLabel").grid(row=0, column=0, columnspan=2, pady=12)
        fields = {}
        for index, label in enumerate(["Username", "Email", "Password"], start=1):
            ttk.Label(frame, text=label).grid(row=index, column=0, sticky="w")
            entry = ttk.Entry(frame, width=36, show="*" if label == "Password" else "")
            entry.grid(row=index, column=1, pady=6)
            fields[label] = entry

        def do_register():
            try:
                self.current_user = self.auth.register(fields["Username"].get(), fields["Email"].get(), fields["Password"].get())
                self.show_dashboard()
            except Exception as exc:
                messagebox.showerror("Registration failed", str(exc))

        ttk.Button(frame, text="Register", command=do_register).grid(row=4, column=0, columnspan=2, sticky="ew", pady=8)
        ttk.Button(frame, text="Back to Login", command=self.show_login).grid(row=5, column=0, columnspan=2, sticky="ew")

    def show_dashboard(self):
        self.clear()
        root = ttk.Frame(self, padding=16)
        root.pack(fill="both", expand=True)

        top = ttk.Frame(root)
        top.pack(fill="x")
        ttk.Label(top, text=f"Welcome, {self.current_user['username']}", style="Header.TLabel").pack(side="left")
        ttk.Button(top, text="Toggle Dark Mode", command=self.toggle_dark_mode).pack(side="right", padx=5)
        ttk.Button(top, text="Logout", command=self.show_login).pack(side="right")

        summary = self.finance.summary(self.current_user["user_id"])
        metrics = ttk.Frame(root)
        metrics.pack(fill="x", pady=14)
        for label, value in [
            ("Total Income", summary["income"]),
            ("Total Expenses", summary["expense"]),
            ("Savings", summary["savings"]),
            ("Budget Used", f"{summary['budget_utilization']}%"),
            ("Health Score", f"{summary['health_score']}/100"),
        ]:
            box = ttk.Frame(metrics, padding=12)
            box.pack(side="left", fill="x", expand=True, padx=4)
            ttk.Label(box, text=label).pack(anchor="w")
            ttk.Label(box, text=str(value), style="Metric.TLabel").pack(anchor="w")

        notebook = ttk.Notebook(root)
        notebook.pack(fill="both", expand=True)
        self._transactions_tab(notebook)
        self._budget_tab(notebook)
        self._goals_tab(notebook)
        self._insights_tab(notebook)
        self._reports_tab(notebook)

    def _transactions_tab(self, notebook):
        tab = ttk.Frame(notebook, padding=12)
        notebook.add(tab, text="Transactions")

        form = ttk.Frame(tab)
        form.pack(fill="x")
        amount = ttk.Entry(form, width=12)
        source_desc = ttk.Entry(form, width=26)
        category = ttk.Combobox(form, values=CATEGORIES, width=18, state="readonly")
        category.set(CATEGORIES[0])
        tx_date = ttk.Entry(form, width=12)
        tx_date.insert(0, "YYYY-MM-DD")
        for idx, (label, widget) in enumerate([("Amount", amount), ("Source / Description", source_desc), ("Category", category), ("Date", tx_date)]):
            ttk.Label(form, text=label).grid(row=0, column=idx, sticky="w", padx=4)
            widget.grid(row=1, column=idx, padx=4, pady=4)

        def add_income():
            try:
                value_date = None if tx_date.get() == "YYYY-MM-DD" else self.finance.valid_date(tx_date.get())
                self.finance.add_income(self.current_user["user_id"], amount.get(), source_desc.get() or "Income", value_date)
                self.show_dashboard()
            except Exception as exc:
                messagebox.showerror("Could not add income", str(exc))

        def add_expense():
            try:
                value_date = None if tx_date.get() == "YYYY-MM-DD" else self.finance.valid_date(tx_date.get())
                self.finance.add_expense(self.current_user["user_id"], amount.get(), category.get(), source_desc.get(), value_date)
                self.show_dashboard()
            except Exception as exc:
                messagebox.showerror("Could not add expense", str(exc))

        ttk.Button(form, text="Add Income", command=add_income).grid(row=1, column=4, padx=4)
        ttk.Button(form, text="Add Expense", command=add_expense).grid(row=1, column=5, padx=4)

        search_frame = ttk.Frame(tab)
        search_frame.pack(fill="x", pady=10)
        search = ttk.Entry(search_frame, width=28)
        filter_category = ttk.Combobox(search_frame, values=["All"] + CATEGORIES, width=18, state="readonly")
        filter_category.set("All")
        ttk.Label(search_frame, text="Search").pack(side="left")
        search.pack(side="left", padx=6)
        filter_category.pack(side="left", padx=6)

        tree = ttk.Treeview(tab, columns=("id", "date", "category", "description", "amount"), show="headings")
        for col in ("id", "date", "category", "description", "amount"):
            tree.heading(col, text=col.title())
        tree.pack(fill="both", expand=True)

        def refresh_list():
            for item in tree.get_children():
                tree.delete(item)
            rows = self.finance.get_expenses(self.current_user["user_id"], filter_category.get(), search.get())
            for row in rows:
                tree.insert("", "end", values=(row["expense_id"], row["date"], row["category"], row["description"], row["amount"]))

        def delete_selected():
            selected = tree.selection()
            if selected:
                expense_id = tree.item(selected[0])["values"][0]
                self.finance.delete_expense(self.current_user["user_id"], expense_id)
                refresh_list()

        ttk.Button(search_frame, text="Apply Filter", command=refresh_list).pack(side="left", padx=4)
        ttk.Button(search_frame, text="Delete Selected Expense", command=delete_selected).pack(side="left", padx=4)
        refresh_list()

    def _budget_tab(self, notebook):
        tab = ttk.Frame(notebook, padding=12)
        notebook.add(tab, text="Budgets")
        category = ttk.Combobox(tab, values=CATEGORIES, width=20, state="readonly")
        category.set(CATEGORIES[0])
        limit = ttk.Entry(tab, width=16)
        category.grid(row=0, column=0, padx=4, pady=4)
        limit.grid(row=0, column=1, padx=4, pady=4)

        def save_budget():
            try:
                self.finance.set_budget(self.current_user["user_id"], category.get(), limit.get())
                self.show_dashboard()
            except Exception as exc:
                messagebox.showerror("Budget error", str(exc))

        ttk.Button(tab, text="Set Budget", command=save_budget).grid(row=0, column=2, padx=4)
        tree = ttk.Treeview(tab, columns=("category", "limit"), show="headings")
        tree.heading("category", text="Category")
        tree.heading("limit", text="Monthly Limit")
        tree.grid(row=1, column=0, columnspan=3, sticky="nsew", pady=8)
        tab.rowconfigure(1, weight=1)
        tab.columnconfigure(1, weight=1)
        for row in self.finance.get_budgets(self.current_user["user_id"]):
            tree.insert("", "end", values=(row["category"], row["budget_limit"]))

    def _goals_tab(self, notebook):
        tab = ttk.Frame(notebook, padding=12)
        notebook.add(tab, text="Savings Goals")
        name = ttk.Entry(tab, width=24)
        target = ttk.Entry(tab, width=14)
        current = ttk.Entry(tab, width=14)
        for index, (label, widget) in enumerate([("Goal", name), ("Target", target), ("Current", current)]):
            ttk.Label(tab, text=label).grid(row=0, column=index, sticky="w")
            widget.grid(row=1, column=index, padx=4)

        def add_goal():
            try:
                self.finance.add_goal(self.current_user["user_id"], name.get(), target.get(), current.get() or 0)
                self.show_dashboard()
            except Exception as exc:
                messagebox.showerror("Goal error", str(exc))

        ttk.Button(tab, text="Add Goal", command=add_goal).grid(row=1, column=3, padx=4)
        tree = ttk.Treeview(tab, columns=("goal", "target", "current", "progress"), show="headings")
        for col in ("goal", "target", "current", "progress"):
            tree.heading(col, text=col.title())
        tree.grid(row=2, column=0, columnspan=4, sticky="nsew", pady=10)
        tab.rowconfigure(2, weight=1)
        for row in self.finance.get_goals(self.current_user["user_id"]):
            progress = 0 if row["target_amount"] == 0 else row["current_amount"] / row["target_amount"] * 100
            tree.insert("", "end", values=(row["goal_name"], row["target_amount"], row["current_amount"], f"{progress:.1f}%"))

    def _insights_tab(self, notebook):
        tab = ttk.Frame(notebook, padding=12)
        notebook.add(tab, text="AI Insights")
        prediction = self.finance.predict_next_month_expense(self.current_user["user_id"])
        ttk.Label(tab, text=f"Predicted next month expenses: {prediction:.2f}", style="Metric.TLabel").pack(anchor="w", pady=6)
        ttk.Label(tab, text="Personalized recommendations").pack(anchor="w")
        for suggestion in self.finance.recommendations(self.current_user["user_id"]):
            ttk.Label(tab, text=f"- {suggestion}").pack(anchor="w", pady=2)

        def create_charts():
            try:
                paths = self.charts.build_dashboard_charts(
                    self.finance.expenses_dataframe(self.current_user["user_id"]),
                    self.finance.income_dataframe(self.current_user["user_id"]),
                )
                messagebox.showinfo("Charts generated", "\n".join(str(path) for path in paths.values()))
            except RuntimeError as exc:
                messagebox.showwarning("Charts unavailable", str(exc))

        ttk.Button(tab, text="Generate Dashboard Charts", command=create_charts).pack(anchor="w", pady=12)

    def _reports_tab(self, notebook):
        tab = ttk.Frame(notebook, padding=12)
        notebook.add(tab, text="Reports")

        def export_all():
            expense_data = self.finance.expenses_dataframe(self.current_user["user_id"])
            income_data = self.finance.income_dataframe(self.current_user["user_id"])
            summary = self.finance.summary(self.current_user["user_id"])
            suggestions = self.finance.recommendations(self.current_user["user_id"])
            exported = [*(str(path) for path in self.exporter.export_csv(expense_data, income_data))]
            warnings = []

            try:
                exported.append(str(self.exporter.export_excel(expense_data, income_data, summary)))
            except RuntimeError as exc:
                warnings.append(str(exc))

            try:
                exported.append(str(self.exporter.export_pdf(summary, suggestions)))
            except RuntimeError as exc:
                warnings.append(str(exc))

            message = "Exported:\n" + "\n".join(exported)
            if warnings:
                message += "\n\nOptional exports skipped:\n" + "\n".join(warnings)
            messagebox.showinfo("Reports exported", message)

        ttk.Label(tab, text="Export your finance data as CSV, Excel, and PDF reports.").pack(anchor="w")
        ttk.Button(tab, text="Export Reports", command=export_all).pack(anchor="w", pady=10)
        ttk.Label(tab, text=f"Reports folder: {Path('reports/generated').resolve()}").pack(anchor="w")

    def toggle_dark_mode(self):
        self.dark_mode = not self.dark_mode
        bg = "#171717" if self.dark_mode else "#f6f7fb"
        self.configure(bg=bg)
        messagebox.showinfo("Theme changed", "Dark mode toggled for the main window.")


if __name__ == "__main__":
    app = SmartExpenseApp()
    app.mainloop()
