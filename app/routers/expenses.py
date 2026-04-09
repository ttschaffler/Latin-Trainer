from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import (
    ExpenseCreate,
    ExpenseListResponse,
    ExpenseResponse,
    ExpenseUpdate,
)
from app.services import expense_service
from app.services.ai_service import ai_service
from app.services.category_service import get_categories

router = APIRouter(prefix="/expenses", tags=["expenses"])


@router.post("/", response_model=ExpenseResponse, status_code=201)
def create_expense(expense_data: ExpenseCreate, db: Session = Depends(get_db)):
    """Create a new expense, optionally with AI categorization."""
    if expense_data.auto_categorize and not expense_data.category_id:
        categories = get_categories(db)
        category_names = [c.name for c in categories]
        result = ai_service.categorize_expense(
            description=expense_data.description,
            merchant=expense_data.merchant,
            amount=expense_data.amount,
            categories=category_names,
        )
        if result["category"]:
            matched = next(
                (c for c in categories if c.name == result["category"]), None
            )
            if matched:
                expense_data.category_id = matched.id

    expense = expense_service.create_expense(db, expense_data)

    if expense_data.auto_categorize and expense.category_id:
        expense.ai_categorized = True
        db.commit()
        db.refresh(expense)

    return expense


@router.get("/", response_model=ExpenseListResponse)
def list_expenses(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    category_id: int | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    db: Session = Depends(get_db),
):
    """List expenses with optional filters."""
    expenses, total, total_amount = expense_service.get_expenses(
        db,
        skip=skip,
        limit=limit,
        category_id=category_id,
        start_date=start_date,
        end_date=end_date,
    )
    return ExpenseListResponse(
        expenses=expenses, total=total, total_amount=total_amount
    )


@router.get("/{expense_id}", response_model=ExpenseResponse)
def get_expense(expense_id: int, db: Session = Depends(get_db)):
    """Get a single expense by ID."""
    expense = expense_service.get_expense(db, expense_id)
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense


@router.patch("/{expense_id}", response_model=ExpenseResponse)
def update_expense(
    expense_id: int, expense_data: ExpenseUpdate, db: Session = Depends(get_db)
):
    """Update an existing expense."""
    expense = expense_service.update_expense(db, expense_id, expense_data)
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense


@router.delete("/{expense_id}", status_code=204)
def delete_expense(expense_id: int, db: Session = Depends(get_db)):
    """Delete an expense."""
    if not expense_service.delete_expense(db, expense_id):
        raise HTTPException(status_code=404, detail="Expense not found")
