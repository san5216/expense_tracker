from argparse import ArgumentParser

def main():
    parser = ArgumentParser(prog="expense-tracker", description="Track personal expenses")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Add expense
    parser_add = subparsers.add_parser(name="add", help="Add a new expense")
    parser_add.add_argument("--description", type=str, help="Description of the expense")
    parser_add.add_argument("--amount", type=float, help="Amount of the expense")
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
    args.func(args)


def add_expense(expense_args):
    ...

def delete_expense(expense_args):
    ...

def list_expenses(expense_args):
    ...

def summarize_expenses(expense_args):
    ...



if __name__=="__main__":
    main()