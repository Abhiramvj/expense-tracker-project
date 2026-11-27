from datetime import datetime, date, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import extract
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.dependencies import get_current_user
from app.models import Expense, User
from app.schemas import ExpenseCreate, ExpenseOut

router = APIRouter(
    prefix="/expenses",
    tags=["Expenses"],
)


@router.post(
    "/",
    response_model=ExpenseOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create an expense",
)
def create_expense(
    payload: ExpenseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Create a new expense for the authenticated user.
    """
    expense = Expense(
        name=payload.name,
        amount=payload.amount,
        category=payload.category,
        owner_id=current_user.id,
    )
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


@router.get(
    "/",
    response_model=List[ExpenseOut],
    summary="Get all expenses or filter by criteria",
)
def get_expenses(
    category: Optional[str] = Query(None, description="Filter by category name"),
    day: Optional[date] = Query(None, description="Filter by specific day (YYYY-MM-DD)"),
    week: Optional[int] = Query(None, ge=1, le=53, description="Filter by calendar week number (1-53)"),
    month: Optional[int] = Query(None, ge=1, le=12, description="Filter by month number (1-12)"),
    year: Optional[int] = Query(None, ge=1900, le=2100, description="Filter by year (e.g. 2026)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Retrieve all expenses for the authenticated user, optionally filtered by category,
    exact day, week, month, and/or year.
    """
    query = db.query(Expense).filter(Expense.owner_id == current_user.id)

    if category:
        query = query.filter(Expense.category.ilike(f"%{category}%"))

    if day:
        query = query.filter(extract("year", Expense.created_at) == day.year)
        query = query.filter(extract("month", Expense.created_at) == day.month)
        query = query.filter(extract("day", Expense.created_at) == day.day)

    if month:
        query = query.filter(extract("month", Expense.created_at) == month)

    if year:
        query = query.filter(extract("year", Expense.created_at) == year)

    if week:
        query = query.filter(extract("week", Expense.created_at) == week)

    return query.order_by(Expense.created_at.desc()).all()


@router.get(
    "/month/{year}/{month}/",
    response_model=List[ExpenseOut],
    summary="Filter expenses by month and year",
)
@router.get(
    "/month/{year}/{month}",
    response_model=List[ExpenseOut],
    include_in_schema=False,
)
def get_expenses_by_month(
    year: int,
    month: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Retrieve all expenses for the specified month and year for the authenticated user.
    """
    if month < 1 or month > 12:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Month must be between 1 and 12",
        )

    expenses = (
        db.query(Expense)
        .filter(
            Expense.owner_id == current_user.id,
            extract("year", Expense.created_at) == year,
            extract("month", Expense.created_at) == month,
        )
        .order_by(Expense.created_at.desc())
        .all()
    )
    return expenses
