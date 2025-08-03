import json
from argparse import ArgumentParser
from datetime import datetime
from dateutil import parser
from pathlib import Path

def main():

    expenses = load_expenses()
    # print(tasks)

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




def add_expense(expense_args, expenses):

    expense_description = ""
    expense_amount = 0.0
    expense_date = None

    next_id = max((expense["id"] for expense in expenses["expenses"]), default=0) + 1

    if expense_args.date:
        expense_date = parser.parse(expense_args.date)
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

def delete_expense(expense_args, expenses):
    ...

def list_expenses(expense_args, expenses):
    ...

def summarize_expenses(expense_args, expenses):
    ...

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



if __name__=="__main__":
    main()