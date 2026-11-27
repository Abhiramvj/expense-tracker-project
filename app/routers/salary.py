from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.dependencies import get_current_user
from app.models import Salary, User
from app.schemas import SalaryCreate, SalaryOut

router = APIRouter(
    prefix="/salaries",
    tags=["Salaries"],
)


@router.post(
    "/",
    response_model=SalaryOut,
    status_code=status.HTTP_201_CREATED,
    summary="Add salary record",
)
def add_salary(
    payload: SalaryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Add or update a salary entry for a specific month and year for the authenticated user.
    """
    existing_salary = (
        db.query(Salary)
        .filter(
            Salary.owner_id == current_user.id,
            Salary.year == payload.year,
            Salary.month == payload.month,
        )
        .first()
    )

    if existing_salary:
        existing_salary.amount = payload.amount
        db.commit()
        db.refresh(existing_salary)
        return existing_salary

    salary = Salary(
        amount=payload.amount,
        month=payload.month,
        year=payload.year,
        owner_id=current_user.id,
    )
    db.add(salary)
    db.commit()
    db.refresh(salary)
    return salary


@router.get(
    "/",
    response_model=List[SalaryOut],
    summary="Get all salary records",
)
def get_salaries(
    year: Optional[int] = Query(None, ge=1900, le=2100, description="Filter by year"),
    month: Optional[int] = Query(None, ge=1, le=12, description="Filter by month"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Retrieve all salary entries for the authenticated user, optionally filtered by year and/or month.
    """
    query = db.query(Salary).filter(Salary.owner_id == current_user.id)

    if year is not None:
        query = query.filter(Salary.year == year)
    if month is not None:
        query = query.filter(Salary.month == month)

    return query.order_by(Salary.year.desc(), Salary.month.desc()).all()
