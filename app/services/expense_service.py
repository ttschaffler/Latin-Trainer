from datetime import datetime

from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.models import Category, Expense
from app.schemas import ExpenseCreate, ExpenseUpdate


def create_expense(db: Session, expense_data: ExpenseCreate) -> Expense:
    expense = Expense(
        amount=expense_data.amount,
        description=expense_data.description,
        merchant=expense_data.merchant,
        category_id=expense_data.category_id,
        date=expense_data.date,
        notes=expense_data.notes,
    )
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


def get_expense(db: Session, expense_id: int) -> Expense | None:
    return (
        db.query(Expense)
        .options(joinedload(Expense.category))
        .filter(Expense.id == expense_id)
        .first()
    )


def get_expenses(
    db: Session,
    skip: int = 0,
    limit: int = 50,
    category_id: int | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
) -> tuple[list[Expense], int, float]:
    query = db.query(Expense).options(joinedload(Expense.category))

    if category_id is not None:
        query = query.filter(Expense.category_id == category_id)
    if start_date is not None:
        query = query.filter(Expense.date >= start_date)
    if end_date is not None:
        query = query.filter(Expense.date <= end_date)

    total = query.count()

    total_amount_result = query.with_entities(func.coalesce(func.sum(Expense.amount), 0.0)).scalar()
    total_amount = float(total_amount_result)

    expenses = query.order_by(Expense.date.desc()).offset(skip).limit(limit).all()

    return expenses, total, total_amount


def update_expense(
    db: Session, expense_id: int, expense_data: ExpenseUpdate
) -> Expense | None:
    expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if not expense:
        return None

    update_data = expense_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(expense, field, value)

    db.commit()
    db.refresh(expense)
    return expense


def delete_expense(db: Session, expense_id: int) -> bool:
    expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if not expense:
        return False
    db.delete(expense)
    db.commit()
    return True


def get_spending_summary(
    db: Session,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
) -> dict:
    """Build a spending summary for AI analysis."""
    query = db.query(Expense).options(joinedload(Expense.category))

    if start_date:
        query = query.filter(Expense.date >= start_date)
    if end_date:
        query = query.filter(Expense.date <= end_date)

    expenses = query.all()

    if not expenses:
        return {"total_expenses": 0, "total_amount": 0, "by_category": {}}

    by_category: dict[str, dict] = {}
    total_amount = 0.0

    for expense in expenses:
        total_amount += expense.amount
        cat_name = expense.category.name if expense.category else "Uncategorized"
        if cat_name not in by_category:
            by_category[cat_name] = {"count": 0, "total": 0.0}
        by_category[cat_name]["count"] += 1
        by_category[cat_name]["total"] += expense.amount

    return {
        "total_expenses": len(expenses),
        "total_amount": round(total_amount, 2),
        "by_category": {
            k: {"count": v["count"], "total": round(v["total"], 2)}
            for k, v in sorted(by_category.items(), key=lambda x: x[1]["total"], reverse=True)
        },
        "date_range": {
            "start": str(min(e.date for e in expenses)),
            "end": str(max(e.date for e in expenses)),
        },
    }
