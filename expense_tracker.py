import calendar
import json

from datetime import datetime
from pathlib import Path
from typing import Dict, Optional

from dateutil import parser as d_parser
from rich.console import Console
from rich.table import Table


class ExpenseTracker:

    def __init__(self, data_file: str = "expenses.json"):
        self.data_file = Path(data_file)
        self.console = Console()

    def load_expenses(self) -> Dict:
        """Load expenses from json file.  Create file if it doesn't exist"""

        if not self.data_file.exists():
            initial_data = {"expenses": []}
            self._save_expenses(initial_data)
            return initial_data

        try:
            with open(self.data_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except(json.JSONDecodeError, FileNotFoundError) as e:
            self.console.print(f"[red]Error loading expenses: {e}[/red]")
            return {"expenses": []}

    def _save_expenses(self, expenses: Dict) -> bool:
        """Save expenses to file"""
        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(expenses, f, indent=2, ensure_ascii=False)
            return True
        except IOError as e:
            self.console.print(f"[red]Error saving expenses: {e}[/red]")
            return False

    def _get_next_id(self, expenses: Dict) -> int:
        """Get next available ID"""
        if not expenses["expenses"]:
            return 1
        else:
            return max((expense["id"] for expense in expenses["expenses"]), default=0) + 1

    def _find_expense_by_id(self, expenses: Dict, expense_id: int) -> Optional[int]:
        """Find expense index by ID"""
        for i, expense in enumerate(expenses["expenses"]):
            if expense["id"] == expense_id:
                return i
        return None

    def add_expense(self, description: str, amount: float, date_str: Optional[str] = None) -> bool:
        """Add a new expense"""

        if amount <= 0:
            self.console.print("[red]Amount must be positive[/red]")
            return False

        try:
            if date_str:
                expense_date = d_parser.parse(date_str)
            else:
                expense_date = datetime.today()
        except ValueError as e:
            self.console.print(f"[red]Error parsing date: {e}[/red]")
            return False

        expenses = self.load_expenses()
        next_id = self._get_next_id(expenses, )

        expense = {
            "id": next_id,
            "description": description.strip(),
            "amount": round(amount, 2),
            "date": expense_date.strftime("%Y-%m-%d")
        }

        expenses["expenses"].append(expense)

        if self._save_expenses(expenses):
            self.console.print(f"[green]Expense added successfully (ID: {next_id})[/green]")
            return True
        return False

    def delete_expense(self, expense_id: int) -> bool:
        """Delete an expense"""
        expenses = self.load_expenses()
        expense_index = self._find_expense_by_id(expenses, expense_id)

        if expense_index is not None:
            deleted_expense = expenses["expenses"].pop(expense_index)
            if self._save_expenses(expenses):
                self.console.print(f"[green]Expense '{deleted_expense["description"]}' deleted successfully[/green]")
                return True
        else:
            self.console.print(f"[red]No expense with ID {expense_id} exists[/red]")
        return False

    def list_expenses(self) -> None:
        """List all expenses"""
        expenses = self.load_expenses()

        if not expenses["expenses"]:
            self.console.print("[yellow]No expenses found[/yellow]")
            return

        table = Table(box=None)

        table.add_column("ID", no_wrap=True)
        table.add_column("Date")
        table.add_column("Description")
        table.add_column("Amount", justify="right")

        for expense in expenses.get("expenses", []):
            expense_id = str(expense["id"])
            expense_date = expense["date"]
            expense_description = expense["description"]
            expense_amount = str(expense["amount"])

            table.add_row(expense_id, expense_date, expense_description, expense_amount)

        self.console.print(table)

    def summarize_expenses(self, month: Optional[int] = None, year: Optional[int] = None) -> None:
        """Display summary of expenses"""
        expenses = self.load_expenses()

        if not expenses["expenses"]:
            self.console.print("[yellow]No expenses found[/yellow]")
            return

        total = 0
        filtered_expenses = []

        for expense in expenses["expenses"]:
            expense_date = datetime.strptime(expense["date"], "%Y-%m-%d")

            include_expense = True
            if month and expense_date.month != month:
                include_expense = False
            if year and expense_date.year != year:
                include_expense = False

            if include_expense:
                total += expense["amount"]
                filtered_expenses.append(expense)

        if month and year:
            period = f"{calendar.month_name[month]} {year}"
        elif month:
            period = calendar.month_name[month]
        elif year:
            period = str(year)
        else:
            period = "all time"

        self.console.print(f"[bold]Summary for {period}:[/bold]")
        self.console.print(f"Total expenses: [green]${total:.2f}[/green]")

