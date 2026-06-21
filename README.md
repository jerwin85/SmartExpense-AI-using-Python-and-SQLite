# SmartExpense AI

SmartExpense AI is a personal finance and expense tracking system built with Python, SQLite, Tkinter, pandas, NumPy, and Matplotlib. It helps users record income, track expenses, set budgets, monitor savings goals, export reports, and receive simple AI-style financial recommendations.

This project is designed as a portfolio-ready desktop application for GitHub, resumes, LinkedIn, and software engineering interviews.

## Features

- User registration and secure login with hashed passwords
- Income tracking with history
- Expense tracking with category, date, description, search, and filters
- Monthly and category-wise budget management
- Savings goal tracking with progress percentage
- Financial dashboard metrics:
  - Total income
  - Total expenses
  - Total savings
  - Budget utilization
  - Financial health score
- AI-powered insights:
  - Next-month expense prediction
  - Top spending category detection
  - Overspending alerts
  - Savings recommendations
  - Unusual transaction warnings
- Data visualization charts:
  - Monthly expense trend
  - Category-wise spending
  - Income vs expense comparison
  - Savings growth
  - Top spending categories
- Report exports:
  - CSV
  - Excel
  - PDF
- Multi-user SQLite data storage
- Tkinter desktop GUI with tabbed navigation

## Tech Stack

- Python 3.x
- SQLite
- Tkinter
- pandas
- NumPy
- Matplotlib
- openpyxl
- scikit-learn ready dependency for future ML upgrades

## Folder Structure

```text
SmartExpense-AI/
|-- database/
|   |-- db_manager.py
|-- models/
|   |-- entities.py
|-- controllers/
|   |-- auth_controller.py
|   |-- finance_controller.py
|-- reports/
|   |-- exporter.py
|-- charts/
|   |-- chart_generator.py
|-- assets/
|-- screenshots/
|-- main.py
|-- requirements.txt
|-- README.md
```

## Installation

1. Clone or download the repository.

2. Create a virtual environment.

```bash
python -m venv .venv
```

3. Activate the virtual environment.

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

4. Install dependencies.

```bash
pip install -r requirements.txt
```

5. Run the application.

```bash
python main.py
```

## How To Use

1. Create a new account from the registration screen.
2. Add income records from the Transactions tab.
3. Add expenses with category, description, and optional date.
4. Set monthly category budgets from the Budgets tab.
5. Add savings goals from the Savings Goals tab.
6. Open AI Insights to view predictions and recommendations.
7. Generate charts and export reports from the Insights and Reports tabs.

Dates should use this format:

```text
YYYY-MM-DD
```

## System Architecture

```text
Tkinter GUI
    |
Controllers
    |-- AuthController
    |-- FinanceController
    |
SQLite Database
    |-- users
    |-- income
    |-- expense
    |-- budget
    |-- savings_goals
    |
Analytics and Reports
    |-- pandas summaries
    |-- NumPy prediction
    |-- Matplotlib charts
    |-- CSV, Excel, PDF export
```

## Database Design

### users

- user_id
- username
- email
- password

### income

- income_id
- user_id
- amount
- source
- date

### expense

- expense_id
- user_id
- amount
- category
- description
- date

### budget

- budget_id
- user_id
- category
- budget_limit

### savings_goals

- goal_id
- user_id
- goal_name
- target_amount
- current_amount

## Screenshots

Add screenshots of the login screen, dashboard, reports, and generated charts in the `screenshots/` folder.

## Future Enhancements

- Voice-based expense entry
- Currency converter
- Recurring income and expenses
- Cloud database sync
- Mobile app version
- Advanced machine learning with scikit-learn
- AI chat assistant for financial guidance
- Full dark theme styling across every widget

## Project Highlights

SmartExpense AI demonstrates Python programming, object-oriented design, SQLite database management, GUI development, data analysis, visualization, report generation, and introductory predictive analytics in one cohesive real-world project.
