from argparse import ArgumentParser

from expense_tracker import ExpenseTracker


def main():
    tracker = ExpenseTracker()

    parser = ArgumentParser(prog="expense-tracker", description="Track personal expenses")
    subparsers = parser.add_subparsers(dest="command", help="Available commands", required=True)

    # Add expense
    parser_add = subparsers.add_parser(name="add", help="Add a new expense")
    parser_add.add_argument("--description", "-d", type=str, help="Description of the expense", required=True)
    parser_add.add_argument("--amount", "-a", type=float, help="Amount of the expense", required=True)
    parser_add.add_argument("--date", type=str, help="Date of the expense")

    # List expenses
    parser_list = subparsers.add_parser(name="list", help="List all expenses")

    # Total of expenses
    parser_summary = subparsers.add_parser(name="summary", help="Total of all expenses")
    parser_summary.add_argument("--month", type=int, choices=range(1, 13), help="Show summary for specific month")
    parser_summary.add_argument("--year", "-y", type=int, help="Show summary for specific year")

    # Delete an expense
    parser_delete = subparsers.add_parser(name="delete", help="Delete an expense")
    parser_delete.add_argument("--id", type=int, help="ID of expense to delete", required=True)

    try:
        args = parser.parse_args()

        if args.command == "add":
            tracker.add_expense(args.description, args.amount, args.date)
        elif args.command == "list":
            tracker.list_expenses()
        elif args.command == "summary":
            tracker.summarize_expenses(args.month, args.year)
        elif args.command == "delete":
            tracker.delete_expense(args.id)

    except KeyboardInterrupt:
        print("\n[yellow]Operation cancelled by user[/yellow]")
    except Exception as e:
        print(f"[red]Unexpected error: {e}[/red]")


if __name__ == "__main__":
    main()
