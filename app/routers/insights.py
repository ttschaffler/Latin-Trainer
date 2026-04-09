from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import (
    BulkExpenseCreate,
    CategorizationRequest,
    CategorizationResult,
    ExpenseResponse,
    SpendingInsight,
)
from app.services import expense_service
from app.services.ai_service import ai_service
from app.services.category_service import get_categories

router = APIRouter(prefix="/ai", tags=["ai-insights"])


@router.post("/categorize", response_model=list[CategorizationResult])
def categorize_expenses(
    request: CategorizationRequest, db: Session = Depends(get_db)
):
    """Use AI to categorize one or more uncategorized expenses."""
    categories = get_categories(db)
    category_names = [c.name for c in categories]
    results = []

    for expense_id in request.expense_ids:
        expense = expense_service.get_expense(db, expense_id)
        if not expense:
            results.append(
                CategorizationResult(
                    expense_id=expense_id,
                    suggested_category="",
                    confidence=0.0,
                    applied=False,
                )
            )
            continue

        ai_result = ai_service.categorize_expense(
            description=expense.description,
            merchant=expense.merchant,
            amount=expense.amount,
            categories=category_names,
        )

        applied = False
        if ai_result["category"] and ai_result["confidence"] >= 0.7:
            matched = next(
                (c for c in categories if c.name == ai_result["category"]),
                None,
            )
            if matched:
                expense.category_id = matched.id
                expense.ai_categorized = True
                db.commit()
                applied = True

        results.append(
            CategorizationResult(
                expense_id=expense_id,
                suggested_category=ai_result["category"],
                confidence=ai_result["confidence"],
                applied=applied,
            )
        )

    return results


@router.get("/insights", response_model=SpendingInsight)
def get_spending_insights(
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    db: Session = Depends(get_db),
):
    """Generate AI-powered spending insights and recommendations."""
    summary = expense_service.get_spending_summary(db, start_date, end_date)

    if summary["total_expenses"] == 0:
        raise HTTPException(
            status_code=404,
            detail="No expenses found for the given date range",
        )

    ai_insights = ai_service.generate_spending_insights(summary)

    top_categories = [
        {"name": name, "total": data["total"], "count": data["count"]}
        for name, data in summary["by_category"].items()
    ]

    return SpendingInsight(
        summary=ai_insights.get("summary", ""),
        top_categories=top_categories,
        trends=ai_insights.get("trends", []),
        recommendations=ai_insights.get("recommendations", []),
    )


@router.post("/parse-expenses", response_model=list[ExpenseResponse])
def parse_and_create_expenses(
    request: BulkExpenseCreate, db: Session = Depends(get_db)
):
    """Parse free-text expense descriptions using AI and create expenses."""
    parsed = ai_service.parse_expenses_from_text(request.text)

    if not parsed:
        raise HTTPException(
            status_code=422,
            detail="Could not parse any expenses from the provided text",
        )

    from app.schemas import ExpenseCreate

    created = []
    for item in parsed:
        try:
            expense_data = ExpenseCreate(
                amount=float(item["amount"]),
                description=item.get("description", "Parsed expense"),
                merchant=item.get("merchant"),
                date=datetime.fromisoformat(item["date"])
                if item.get("date")
                else datetime.now(),
            )
            expense = expense_service.create_expense(db, expense_data)
            created.append(expense)
        except (KeyError, ValueError, TypeError):
            continue

    if not created:
        raise HTTPException(
            status_code=422,
            detail="Failed to create expenses from parsed data",
        )

    return created
