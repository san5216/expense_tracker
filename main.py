import calendar
import json
from argparse import ArgumentParser
from datetime import datetime
from pathlib import Path

from dateutil import parser as d_parser
from rich.console import Console
from rich.table import Table


def main():
    expenses = load_expenses()

    # Create arguments
    parser = ArgumentParser(prog="expense-tracker", description="Track personal expenses")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Add expense
    parser_add = subparsers.add_parser(name="add", help="Add a new expense")
    parser_add.add_argument("--description", type=str, help="Description of the expense", required=True)
    parser_add.add_argument("--amount", type=float, help="Amount of the expense", required=True)
    parser_add.add_argument("--date", type=str, help="Date of the expense")
    parser_add.set_defaults(func=add_expense)

    # List expenses
    parser_list = subparsers.add_parser(name="list", help="List all expenses")
    parser_list.set_defaults(func=list_expenses)

    # Total of expenses
    parser_summary = subparsers.add_parser(name="summary", help="Total of all expenses")
    parser_summary.add_argument("--month", type=int, help="Show summary for specific month")
    parser_summary.set_defaults(func=summarize_expenses)

    # Delete an expense
    parser_delete = subparsers.add_parser(name="delete", help="Delete an expense")
    parser_delete.add_argument("--id", type=int, help="ID of expense to delete")
    parser_delete.set_defaults(func=delete_expense)

    args = parser.parse_args()
    args.func(args, expenses)


def add_expense(expense_args, expenses) -> None:
    """Add a new expense"""
    next_id = max((expense["id"] for expense in expenses["expenses"]), default=0) + 1

    if expense_args.date:
        expense_date = d_parser.parse(expense_args.date)
    else:
        expense_date = datetime.today()

    expense = {
        "id": next_id,
        "description": expense_args.description,
        "amount": expense_args.amount,
        "date": expense_date.strftime("%Y-%m-%d")
    }

    expenses["expenses"].append(expense)

    with open("expenses.json", "w") as f:
        json.dump(expenses, f, indent=2)

    print(f"Expense added successfully (ID: {next_id})")


def delete_expense(expense_args, expenses) -> None:
    """Delete an expense"""
    found = False
    for i, expense in enumerate(expenses.get("expenses", [])):
        if expense_args.id == expense["id"]:
            del expenses["expenses"][i]

            with open("expenses.json", "w") as f:
                json.dump(expenses, f, indent=2)

            print("Expense deleted successfully")

            found = True

    if not found:
        print(f"No expense with ID {expense_args.id} exists")


def list_expenses(expense_args, expenses) -> None:
    """List all expenses"""

    table = Table(box=None)

    table.add_column("ID")
    table.add_column("Date")
    table.add_column("Description")
    table.add_column("Amount")

    for expense in expenses.get("expenses", []):

        expense_id = str(expense["id"])
        expense_date = expense["date"]
        expense_description = expense["description"]
        expense_amount = str(expense["amount"])

        table.add_row(expense_id, expense_date, expense_description, expense_amount)

    console = Console()
    console.print(table)

def summarize_expenses(expense_args, expenses) -> None:
    """Display total of all expenses in a given month.  If no month provided, displays total of all expenses"""

    expense_total = 0

    if expense_args.month:
        for expense in expenses.get("expenses", []):
            if expense["date"] == expense_args.month:
                expense_total += expense["amount"]
    else:
        for expense in expenses.get("expenses", []):
            expense_total += expense["amount"]

    if expense_args.month:
        print(f"Total expenses for {calendar.month_name[expense_args.month]}: ${expense_total}")
    else:
        print(f"Total expenses: ${expense_total}")

def load_expenses():
    """Load expenses from json file. Creates expense file if it doesn't exist"""

    base_path = Path(__file__).parent.resolve()
    expense_file = base_path / "expenses.json"
    if not expense_file.exists():
        initial_data = {"expenses": []}
        with open(expense_file, "w") as f:
            json.dump(initial_data, f, indent=2)

    try:
        with open(expense_file) as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return {"expenses": []}


if __name__ == "__main__":
    main()
