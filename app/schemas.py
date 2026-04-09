from datetime import datetime

from pydantic import BaseModel, Field


# --- Category Schemas ---


class CategoryCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: str | None = None
    color: str = Field(default="#6B7280", pattern=r"^#[0-9A-Fa-f]{6}$")


class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = None
    color: str | None = Field(default=None, pattern=r"^#[0-9A-Fa-f]{6}$")


class CategoryResponse(BaseModel):
    id: int
    name: str
    description: str | None
    color: str
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Expense Schemas ---


class ExpenseCreate(BaseModel):
    amount: float = Field(..., gt=0)
    description: str = Field(..., min_length=1)
    merchant: str | None = None
    category_id: int | None = None
    date: datetime
    notes: str | None = None
    auto_categorize: bool = Field(
        default=False,
        description="Use AI to automatically categorize this expense",
    )


class ExpenseUpdate(BaseModel):
    amount: float | None = Field(default=None, gt=0)
    description: str | None = Field(default=None, min_length=1)
    merchant: str | None = None
    category_id: int | None = None
    date: datetime | None = None
    notes: str | None = None


class ExpenseResponse(BaseModel):
    id: int
    amount: float
    description: str
    merchant: str | None
    category_id: int | None
    category: CategoryResponse | None
    date: datetime
    ai_categorized: bool
    notes: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ExpenseListResponse(BaseModel):
    expenses: list[ExpenseResponse]
    total: int
    total_amount: float


# --- AI / Insights Schemas ---


class CategorizationRequest(BaseModel):
    expense_ids: list[int] = Field(
        ..., min_length=1, description="IDs of expenses to categorize"
    )


class CategorizationResult(BaseModel):
    expense_id: int
    suggested_category: str
    confidence: float
    applied: bool


class SpendingInsight(BaseModel):
    summary: str
    top_categories: list[dict]
    trends: list[str]
    recommendations: list[str]


class BulkExpenseCreate(BaseModel):
    text: str = Field(
        ...,
        min_length=1,
        description="Free-text description of expenses to parse via AI",
    )
