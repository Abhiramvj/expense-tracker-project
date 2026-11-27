from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy import extract, func
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.dependencies import get_current_user
from app.models import Expense, Salary, User
from app.schemas import TotalsOut

router = APIRouter(
    prefix="/totals",
    tags=["Totals"],
)


@router.get(
    "/",
    response_model=TotalsOut,
    summary="Get total expense, total salary, and remaining amount",
)
def get_totals(
    year: Optional[int] = Query(None, ge=1900, le=2100, description="Optional year filter"),
    month: Optional[int] = Query(None, ge=1, le=12, description="Optional month filter"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Calculate total expense, total salary, and remaining amount for the authenticated user.
    Can be calculated globally (all-time) or scoped to a specific year and month.
    """
    expense_query = db.query(func.coalesce(func.sum(Expense.amount), 0.0)).filter(
        Expense.owner_id == current_user.id
    )
    salary_query = db.query(func.coalesce(func.sum(Salary.amount), 0.0)).filter(
        Salary.owner_id == current_user.id
    )

    if year is not None:
        expense_query = expense_query.filter(extract("year", Expense.created_at) == year)
        salary_query = salary_query.filter(Salary.year == year)

    if month is not None:
        expense_query = expense_query.filter(extract("month", Expense.created_at) == month)
        salary_query = salary_query.filter(Salary.month == month)

    total_expense = float(expense_query.scalar() or 0.0)
    total_salary = float(salary_query.scalar() or 0.0)
    remaining_amount = round(total_salary - total_expense, 2)

    return TotalsOut(
        total_expenses=round(total_expense, 2),
        total_salary=round(total_salary, 2),
        remaining_amount=remaining_amount,
    )
