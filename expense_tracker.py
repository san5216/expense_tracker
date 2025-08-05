import calendar
import sqlite3

from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional, Tuple

from dateutil import parser as d_parser
from rich.console import Console
from rich.table import Table


class ExpenseTracker:

    def __init__(self, db_file: str = "expenses.db"):
        self.data_file = Path(db_file)
        self.console = Console()
        self._init_database()

    def _init_database(self) -> None:
        """Initialize the database with the required tables"""
        with self._get_db_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    description TEXT NOT NULL,
                    amount REAL NOT NULL CHECK(amount > 0),
                    date DATE NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            conn.execute("CREATE INDEX IF NOT EXISTS idx_expenses_date ON expenses(date)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_expenses_amount ON expenses(amount)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_expenses_created_at ON expenses(created_at)")

            conn.commit()

    @contextmanager
    def _get_db_connection(self):
        """Context manager for database connections"""
        conn = None

        try:
            conn = sqlite3.connect(self.data_file)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON")
            yield conn
        except sqlite3.Error as e:
            if conn:
                conn.rollback()
            self.console.print(f"[red]Database error: {e}[/red]")
        finally:
            if conn:
                conn.close()


    def add_expense(self, description: str, amount: float, date_str: Optional[str] = None) -> bool:
        """Add a new expense"""

        if amount <= 0:
            self.console.print("[red]Amount must be positive[/red]")
            return False

        try:
            if date_str:
                expense_date = d_parser.parse(date_str).date()
            else:
                expense_date = datetime.today().date()
        except ValueError as e:
            self.console.print(f"[red]Error parsing date: {e}[/red]")
            return False

        try:
            with self._get_db_connection() as conn:
                cursor = conn.execute(
                    "INSERT INTO expenses (description, amount, date) VALUES (?, ?, ?)",
                    (description.strip(), round(amount, 2), expense_date)
                )
                expense_id = cursor.lastrowid
                conn.commit()

            self.console.print(f"[green]Expense added successfully (ID {expense_id})[/green]")
            return True
        except sqlite3.Error:
            self.console.print(f"[red]Error adding expense: {e}[/red]")


    def delete_expense(self, expense_id: int) -> bool:
        """Delete an expense by ID"""

        try:
            with self._get_db_connection() as conn:
                cursor = conn.execute(
                    "SELECT description FROM expenses WHERE id = ?", (expense_id,)
                )
                expense = cursor.fetchone()

                if not expense:
                    self.console.print(f"[red]No expense with ID {expense_id} exists[/red]")
                    return False

                conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
                conn.commit()

                self.console.print(f"[green]Expense '{expense["description"]}' deleted successfully[/green]")
                return True

        except sqlite3.Error as e:
            self.console.print(f"[red]Error deleting expense: {e}[/red]")
            return False


    def list_expenses(self) -> None:
        """List all expenses"""

        try:
            with self._get_db_connection() as conn:
                cursor = conn.execute("SELECT id, description, amount, date FROM expenses")
                expenses = cursor.fetchall()

                if not expenses:
                    self.console.print("[yellow]No expenses found[/yellow]")
                    return


                table = Table(box=None)

                table.add_column("ID", no_wrap=True)
                table.add_column("Date")
                table.add_column("Description")
                table.add_column("Amount", justify="right")

                for expense in expenses:
                    table.add_row(
                        str(expense["id"]),
                        expense["date"],
                        expense["description"],
                        f"{expense["amount"]:.2f}"
                    )

                self.console.print(table)

        except sqlite3.Error as e:
            self.console.print(f"[red]Error listing expenses: {e}[/red]")

    def summarize_expenses(self, month: Optional[int] = None, year: Optional[int] = None) -> None:
        """Display summary of expenses"""

        where_conditions = []
        params = []

        if month:
            where_conditions.append("strftime('%m', date) = ?")
            params.append(f"{month:02d}")

        if year:
            where_conditions.append("strftime('%Y', date) = ?")
            params.append(str(year))

        where_clause = " AND ".join(where_conditions)

        if where_clause:
            where_clause = "WHERE " + where_clause

        try:
            with self._get_db_connection() as conn:
                summary_query = f"""
                    SELECT
                        COUNT(*) as count,
                        SUM(amount) as total
                    FROM expenses {where_clause}
                """

                cursor = conn.execute(summary_query, params)
                summary = cursor.fetchone()

                monthly_query = f"""
                    SELECT 
                        strftime('%Y-%m', date) as month,
                        COUNT(*) as count,
                        SUM(amount) as total
                    FROM expenses {where_clause}
                    GROUP BY strftime('%Y-%m', date)
                    ORDER BY month DESC
                """

                cursor = conn.execute(monthly_query, params)
                monthly_data = cursor.fetchall()

                if summary['count'] == 0:
                    self.console.print("[yellow]No expenses found for these dates[/yellow]")
                    return

                period_desc = []
                if month:
                    period_desc.append(calendar.month_name[month])
                if year:
                    period_desc.append(str(year))

                period = " ".join(period_desc) if period_desc else "all time"

                self.console.print(f"[bold]Summary for {period}:[/bold]")
                self.console.print(f"Total expenses: [green]${summary["total"]:.2f}[/green]")


        except sqlite3.Error as e:
            self.console.print(f"[red]Error generating summary: {e}[/red]")


